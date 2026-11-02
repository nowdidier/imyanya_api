import re
from datetime import date

from django.db import transaction
from django.utils import timezone

from authentication.models import User
from common.models import Career, City, Location
from configs import variable_system as var_sys
from info.models import Company
from job.models import JobPost

from .formatting import format_opportunity
from .models import Opportunity


AUTOMATION_EMAIL = "opportunities@imyanya.rw"
AUTOMATION_COMPANY_NAME = "Imyanya Opportunities"
AUTOMATION_PHONE = "+250789690247"
AUTOMATION_TAX_CODE = "IMYANYA-AUTO"


def _get_automation_user():
    user = User.objects.filter(email=AUTOMATION_EMAIL).first()
    if user:
        changed = False
        if user.role_name != var_sys.EMPLOYER:
            user.role_name = var_sys.EMPLOYER
            changed = True
        if not user.has_company:
            user.has_company = True
            changed = True
        if not user.is_verify_email:
            user.is_verify_email = True
            changed = True
        if changed:
            user.save(update_fields=["role_name", "has_company", "is_verify_email"])
        return user

    return User.objects.create_user(
        email=AUTOMATION_EMAIL,
        full_name="Imyanya Opportunities",
        password=None,
        role_name=var_sys.EMPLOYER,
        has_company=True,
        is_verify_email=True,
    )


def _get_automation_company(user):
    company = Company.objects.filter(user=user).first()
    if company:
        return company

    company = Company.objects.filter(company_name=AUTOMATION_COMPANY_NAME).first()
    if company:
        company.user = user
        company.save(update_fields=["user"])
        return company

    return Company.objects.create(
        company_name=AUTOMATION_COMPANY_NAME,
        company_email=AUTOMATION_EMAIL,
        company_phone=AUTOMATION_PHONE,
        tax_code=AUTOMATION_TAX_CODE,
        employee_size=2,
        field_operation="Opportunities aggregation",
        description=(
            "Imyanya Opportunities aggregates publicly advertised jobs, "
            "internships, scholarships, tenders, fellowships, and training "
            "opportunities from verified public sources."
        ),
        user=user,
    )


def _get_location(location_text):
    address = (location_text or "Rwanda").strip()[:255]
    city = City.objects.filter(name__iexact=address).first()
    location = Location.objects.filter(
        city=city,
        district=None,
        address=address,
    ).first()
    if location:
        return location
    return Location.objects.create(city=city, address=address)


def _get_career(kind):
    career_name = {
        Opportunity.Kind.JOB: "Jobs",
        Opportunity.Kind.INTERNSHIP: "Internships",
        Opportunity.Kind.SCHOLARSHIP: "Scholarships",
        Opportunity.Kind.TENDER: "Tenders",
        Opportunity.Kind.FELLOWSHIP: "Fellowships",
        Opportunity.Kind.TRAINING: "Training",
    }.get(kind, "Jobs")

    career = Career.objects.filter(name__iexact=career_name).first()
    if career:
        return career
    return Career.objects.create(name=career_name)


def _map_job_type(kind, text):
    value = (text or "").lower()
    if kind == Opportunity.Kind.INTERNSHIP:
        return 6
    if kind == Opportunity.Kind.TENDER:
        return 5
    if kind in (
        Opportunity.Kind.SCHOLARSHIP,
        Opportunity.Kind.FELLOWSHIP,
        Opportunity.Kind.TRAINING,
    ):
        return 7
    if "part-time" in value or "part time" in value:
        return 3
    if "temporary" in value:
        return 2
    if "consult" in value:
        return 5
    return 1


def _map_experience(text):
    value = (text or "").lower()
    if "no experience" in value or "entry level" in value:
        return 1
    if "less than 1" in value or "< 1" in value:
        return 2
    match = re.search(r"(\d+)\s*(?:\+|-|to)?\s*year", value)
    if match:
        years = int(match.group(1))
        if years <= 0:
            return 1
        if years == 1:
            return 3
        if years == 2:
            return 4
        if years == 3:
            return 5
        if years == 4:
            return 6
        if years == 5:
            return 7
        return 8
    if "more than 5" in value or "5+" in value:
        return 8
    return 1


def _map_academic_level(text):
    value = (text or "").lower()
    if "phd" in value or "doctor" in value or "master" in value or "postgraduate" in value:
        return 1
    if "bachelor" in value or "a0" in value or "university" in value:
        return 2
    if "diploma" in value or "college" in value or "a1" in value:
        return 3
    if "high school" in value or "secondary" in value or "a2" in value:
        return 5
    if "certificate" in value:
        return 6
    return 2


def _map_workplace(text):
    value = (text or "").lower()
    if "remote" in value:
        return 3
    if "hybrid" in value:
        return 2
    return 1


def publish_opportunity(opportunity):
    if opportunity.job_post_id:
        return opportunity.job_post

    formatted = format_opportunity(opportunity, opportunity.source)
    user = _get_automation_user()
    company = _get_automation_company(user)
    location = _get_location(opportunity.location)
    career = _get_career(opportunity.kind)

    combined_text = " ".join(
        [
            opportunity.title,
            opportunity.description,
            opportunity.requirements,
            opportunity.location,
        ]
    )
    is_urgent = bool(
        opportunity.deadline
        and (opportunity.deadline - date.today()).days <= 7
    )

    try:
        with transaction.atomic():
            job_post = JobPost.objects.create(
                job_name=(opportunity.title or "Opportunity")[:255],
                deadline=opportunity.deadline,
                quantity=max(opportunity.quantity or 1, 1),
                gender_required=None,
                job_description=formatted["description"],
                job_requirement=formatted["requirements"],
                benefits_enjoyed=formatted["benefits"],
                position=5,
                type_of_workplace=_map_workplace(combined_text),
                experience=_map_experience(combined_text),
                academic_level=_map_academic_level(combined_text),
                job_type=_map_job_type(opportunity.kind, combined_text),
                salary_min=0,
                salary_max=0,
                is_hot=False,
                is_urgent=is_urgent,
                status=var_sys.JOB_POST_STATUS[2][0],
                contact_person_name=AUTOMATION_COMPANY_NAME,
                contact_person_phone=AUTOMATION_PHONE,
                contact_person_email=AUTOMATION_EMAIL,
                career=career,
                location=location,
                user=user,
                company=company,
            )

            opportunity.status = Opportunity.Status.PUBLISHED
            opportunity.published_at = timezone.now()
            opportunity.job_post = job_post
            opportunity.ai_formatted = formatted["ai_used"]
            opportunity.save(
                update_fields=[
                    "status",
                    "published_at",
                    "job_post",
                    "ai_formatted",
                ]
            )
    except Exception as error:
        opportunity.status = Opportunity.Status.FAILED
        opportunity.validation_notes = f"Publishing failed: {error}"
        opportunity.save(update_fields=["status", "validation_notes"])
        raise

    return job_post
