from django.shortcuts import render
from django.views.decorators.http import require_POST

from core.views import get_active_product, get_default_finish, get_grinder_data

from .forms import WaitlistForm
from .services import sign_up


def make_form(product, data=None):
    finishes = product.finishes.all() if product else None
    return WaitlistForm(data, finishes=finishes)


def pre_order(request):
    """The pre-order page: the big type, the 3D grinder and the waitlist form."""
    product = get_active_product()
    grinder_data = get_grinder_data(product)

    return render(request, "waitlist/pre_order.html", {
        "product": product,
        "grinder_data": grinder_data,
        "default_finish": get_default_finish(grinder_data),
        "waitlist_form": make_form(product),
    })


@require_POST
def join(request):
    """
    Handle a waitlist signup. HTMX gets just the signup block back (the form
    with errors, or the result). Without JavaScript the whole pre-order page
    is shown with the same block in it.
    """
    product = get_active_product()
    form = make_form(product, request.POST)
    context = {"waitlist_form": form}

    if form.is_bot():
        # Look exactly like a success, but save nothing
        context.update(result="joined", email=request.POST.get("email", ""))
    elif form.is_valid():
        signup, created = sign_up(form.cleaned_data["email"], form.cleaned_data["preferred_finish"])
        context.update(result="joined" if created else "already", email=signup.email)

    if request.htmx:
        return render(request, "waitlist/partials/signup.html", context)

    grinder_data = get_grinder_data(product)
    context.update(product=product, grinder_data=grinder_data, default_finish=get_default_finish(grinder_data))
    return render(request, "waitlist/pre_order.html", context)