from fastapi import APIRouter

from booking.api.routes import (
    booking,
    country,
    currency_unit,
    domain_name,
    media,
    organization,
    organization_type,
    public_website,
    room,
    room_amenity,
    room_type,
    website,
)

# from auth.core.config import settings

api_router = APIRouter()
api_router.include_router(organization_type.router, prefix="/organization-type")
api_router.include_router(organization.router, prefix="/organization")
api_router.include_router(domain_name.router, prefix="/domain-name")
api_router.include_router(website.router, prefix="/website")
api_router.include_router(public_website.router, prefix="/public/website")
api_router.include_router(currency_unit.router, prefix="/currency-unit")
api_router.include_router(country.router, prefix="/country")
api_router.include_router(room_amenity.router, prefix="/room-amenity")
api_router.include_router(room_type.router, prefix="/room-type")
api_router.include_router(room.router, prefix="/room")
api_router.include_router(booking.router, prefix="/booking")
api_router.include_router(media.router, prefix="/media")


# if settings.ENVIRONMENT == "local":
#     api_router.include_router(private.router)
