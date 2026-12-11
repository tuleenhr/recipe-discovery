from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse

from recipes.models import Report, Recipe
from recipes.forms import ReportForm
from django.contrib import messages   


@staff_member_required
def moderation_reports(request):
    """Display all reports in the moderation dashboard (staff only)."""
    reports = Report.objects.all().order_by("-created_at")
    return render(request, "moderation_reports.html", {"reports": reports})


@staff_member_required
def update_report_status(request, report_id):
    """Allow staff to update the status of a report."""
    report = get_object_or_404(Report, id=report_id)

    new_status = request.POST.get("status")
    if new_status in ["open", "resolved", "dismissed"]:
        report.status = new_status
        report.save()
        messages.success(request, f"Report status updated to '{new_status}'.")  

    return redirect(reverse("moderation_reports"))


@login_required
def report_recipe(request, recipe_id):
    """Allow a logged-in user to report a recipe."""
    recipe = get_object_or_404(Recipe, id=recipe_id)

    if request.method == "POST":
        form = ReportForm(request.POST)
        if form.is_valid():
            report = form.save(commit=False)
            report.recipe = recipe
            report.reporter = request.user
            report.save()

            messages.success(request, "Your report has been submitted successfully!")  

            return redirect(reverse("recipe_detail", args=[recipe.id]))

    else:
        form = ReportForm()

    return render(request, "report_recipe.html", {
        "form": form,
        "recipe": recipe,
    })