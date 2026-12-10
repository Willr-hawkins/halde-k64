"""Add, edit, delete and reorder the product content (finishes, parts, specs, brew methods)."""

from django.contrib import messages
from django.db import transaction
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from core.views import get_active_product

from .decorators import manager_required
from .sections import SECTIONS


def get_section_and_product(section_slug):
    section = SECTIONS.get(section_slug)
    product = get_active_product()
    if section is None or product is None:
        raise Http404
    return section, product


def list_context(section, product, moved=None, direction=None):
    return {
        "section": section,
        "items": section.objects(product),
        "moved": moved,
        "direction": direction,
    }


@manager_required
def manage_list(request, section):
    section, product = get_section_and_product(section)
    return render(request, "dashboard/manage/list.html", list_context(section, product))


@manager_required
def manage_form(request, section, pk=None):
    """Add (no pk) or edit (pk) one item."""
    section, product = get_section_and_product(section)
    if pk is None and not section.can_add:
        raise Http404
    instance = get_object_or_404(section.objects(product), pk=pk) if pk else None

    form = section.form(request.POST or None, instance=instance, product=product)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            item = form.save(commit=False)
            if instance is None:
                # New items go to the end of the list
                last = section.objects(product).order_by("-order").values_list("order", flat=True).first()
                item.order = 0 if last is None else last + 1
            item.save()
        messages.success(request, f"Saved {item}." if instance else f"Added {item}.")
        return redirect("dashboard:manage_list", section=section.slug)

    return render(request, "dashboard/manage/form.html", {"section": section, "form": form, "item": instance})


@manager_required
def manage_delete(request, section, pk):
    """Ask first; delete on POST. The default finish can't be deleted."""
    section, product = get_section_and_product(section)
    if not section.can_delete:
        raise Http404
    item = get_object_or_404(section.objects(product), pk=pk)
    blocked = getattr(item, "is_default", False)

    if request.method == "POST" and not blocked:
        name = str(item)
        item.delete()
        messages.success(request, f"Deleted {name}.")
        return redirect("dashboard:manage_list", section=section.slug)

    signups = item.waitlist_signups.count() if hasattr(item, "waitlist_signups") else 0
    return render(request, "dashboard/manage/delete.html", {
        "section": section,
        "item": item,
        "blocked": blocked,
        "signups": signups,
    })


@manager_required
@require_POST
def manage_move(request, section, pk, direction):
    """Move an item one place up or down, then renumber the whole list 0, 1, 2…"""
    section, product = get_section_and_product(section)
    if direction not in ("up", "down"):
        raise Http404

    with transaction.atomic():
        items = list(section.objects(product).select_for_update())
        index = next((i for i, item in enumerate(items) if item.pk == pk), None)
        if index is None:
            raise Http404
        target = index - 1 if direction == "up" else index + 1
        if 0 <= target < len(items):
            items[index], items[target] = items[target], items[index]
        for order, item in enumerate(items):
            item.order = order
        section.model.objects.bulk_update(items, ["order"])

    if request.htmx:
        context = list_context(section, product, moved=pk, direction=direction)
        return render(request, "dashboard/manage/partials/items.html", context)
    return redirect("dashboard:manage_list", section=section.slug)