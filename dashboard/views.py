import csv
from datetime import timedelta

from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Count
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from core.views import get_active_product
from waitlist.emails import send_confirmation
from waitlist.models import WaitlistSignup

from .decorators import manager_required
from .forms import WaitlistFilterForm
from .sections import SECTIONS

PAGE_SIZE = 25


def finish_breakdown(product, total):
    """How many signups prefer each finish, plus "no preference", with a share of the total."""
    # order_by() clears the model's default ordering, which would otherwise split the groups
    grouped = WaitlistSignup.objects.order_by().values("preferred_finish").annotate(n=Count("pk"))
    counts = {row["preferred_finish"]: row["n"] for row in grouped}
    finishes = list(product.finishes.all()) if product else []
    rows = [{"name": f.name, "colour": f.body_colour, "count": counts.get(f.pk, 0)} for f in finishes]
    rows.append({"name": "No preference", "colour": None, "count": counts.get(None, 0)})
    for row in rows:
        row["percent"] = round(row["count"] * 100 / total) if total else 0
    return rows


@manager_required
def home(request):
    """Dashboard overview: the numbers that matter, and links to everything else."""
    product = get_active_product()
    signups = WaitlistSignup.objects.all()
    total = signups.count()

    return render(request, "dashboard/home.html", {
        "total": total,
        "this_week": signups.filter(created_at__gte=timezone.now() - timedelta(days=7)).count(),
        "failed": signups.filter(confirmation_sent=False).exclude(confirmation_error="").count(),
        "breakdown": finish_breakdown(product, total),
        "recent": signups.select_related("preferred_finish")[:5],
        "sections": SECTIONS.values(),
    })


def filtered_signups(request):
    form = WaitlistFilterForm(request.GET)
    signups = form.apply(WaitlistSignup.objects.select_related("preferred_finish"))
    return form, signups


@manager_required
def waitlist(request):
    """Everyone on the waitlist. HTMX requests get just the results, for live search and paging."""
    form, signups = filtered_signups(request)
    page = Paginator(signups, PAGE_SIZE).get_page(request.GET.get("page"))
    product = get_active_product()

    # Keep the current filters in the paging and export links
    params = request.GET.copy()
    params.pop("page", None)

    context = {
        "form": form,
        "page": page,
        "query_string": params.urlencode(),
        "finishes": product.finishes.all() if product else [],
        "filtering": any(form.data.get(key) for key in ("q", "finish")),
        "total": WaitlistSignup.objects.count(),
    }
    if request.htmx:
        return render(request, "dashboard/partials/waitlist_results.html", {**context, "oob": True})
    return render(request, "dashboard/waitlist.html", context)


def safe_cell(value):
    """Stop a spreadsheet treating a cell as a formula (CSV injection)."""
    value = str(value)
    return f"'{value}" if value[:1] in ("=", "+", "-", "@", "\t", "\r") else value


@manager_required
def waitlist_export(request):
    """Download the (filtered) waitlist as a CSV file."""
    _, signups = filtered_signups(request)
    stamp = timezone.localtime().strftime("%Y-%m-%d")

    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = f'attachment; filename="halde-k64-waitlist-{stamp}.csv"'

    writer = csv.writer(response)
    writer.writerow(["Email", "Preferred finish", "Signed up", "Confirmation sent", "Confirmation error"])
    for signup in signups:
        writer.writerow([
            safe_cell(signup.email),
            signup.preferred_finish.name if signup.preferred_finish else "",
            timezone.localtime(signup.created_at).strftime("%Y-%m-%d %H:%M"),
            "Yes" if signup.confirmation_sent else "No",
            safe_cell(signup.confirmation_error),
        ])
    return response


@manager_required
def waitlist_remove(request, pk):
    """Remove someone from the waitlist (for removal requests). Asks first; deletes on POST."""
    signup = get_object_or_404(WaitlistSignup, pk=pk)

    if request.method == "POST":
        email = signup.email
        signup.delete()
        messages.success(request, f"{email} has been removed from the waitlist.")
        return redirect("dashboard:waitlist")

    return render(request, "dashboard/waitlist_remove.html", {"signup": signup})


@manager_required
@require_POST
def waitlist_resend(request, pk):
    """Try the confirmation email again. HTMX gets the updated row back."""
    signup = get_object_or_404(WaitlistSignup, pk=pk)
    send_confirmation(signup.pk)
    signup.refresh_from_db()

    if request.htmx:
        return render(request, "dashboard/partials/waitlist_row.html", {"signup": signup, "just_resent": True})

    if signup.confirmation_sent:
        messages.success(request, f"Confirmation sent to {signup.email}.")
    else:
        messages.error(request, f"The confirmation to {signup.email} failed again: {signup.confirmation_error}")
    return redirect("dashboard:waitlist")