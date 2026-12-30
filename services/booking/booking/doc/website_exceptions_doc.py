from booking.schemas.common_schemas import ApiErrorResponse
from booking.types.error_codes import ErrorCodes

# OpenAPI response docs of the domain-name and website exceptions.
WEBSITE_EXCEPTIONS_DOC = {
    "DomainNameInvalidException": {
        400: {
            "description": "The web address is not valid.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "The web address is not valid.",
                        "errorCode": ErrorCodes.DOMAIN_NAME_INVALID,
                    }
                }
            },
        }
    },
    "DomainNameTakenException": {
        409: {
            "description": "This web address is already taken.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "This web address is already taken.",
                        "errorCode": ErrorCodes.DOMAIN_NAME_TAKEN,
                    }
                }
            },
        }
    },
    "DomainNameReservedException": {
        409: {
            "description": "This web address is reserved.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "This web address is reserved.",
                        "errorCode": ErrorCodes.DOMAIN_NAME_RESERVED,
                    }
                }
            },
        }
    },
    "DomainNameRequiredException": {
        400: {
            "description": "Choose a web address for the organization.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "Choose a web address for the organization.",
                        "errorCode": ErrorCodes.DOMAIN_NAME_REQUIRED,
                    }
                }
            },
        }
    },
    "DomainNameNotFoundException": {
        404: {
            "description": "The web address was not found.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "The web address was not found.",
                        "errorCode": ErrorCodes.DOMAIN_NAME_NOT_FOUND,
                    }
                }
            },
        }
    },
    "DomainNameNotReservedException": {
        409: {
            "description": "This web address is not reserved.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "This web address is not reserved.",
                        "errorCode": ErrorCodes.DOMAIN_NAME_NOT_RESERVED,
                    }
                }
            },
        }
    },
    "DomainNameAssignedException": {
        409: {
            "description": "This web address belongs to an organization.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "This web address belongs to an organization.",
                        "errorCode": ErrorCodes.DOMAIN_NAME_ASSIGNED,
                    }
                }
            },
        }
    },
    "OrganizationSubdomainMissingException": {
        409: {
            "description": "The organization has no web address.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "The organization has no web address.",
                        "errorCode": ErrorCodes.ORGANIZATION_SUBDOMAIN_MISSING,
                    }
                }
            },
        }
    },
    "WebsiteNotFoundException": {
        404: {
            "description": "The organization has no website yet.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "The organization has no website yet.",
                        "errorCode": ErrorCodes.WEBSITE_NOT_FOUND,
                    }
                }
            },
        }
    },
    "WebsiteAlreadyExistsException": {
        409: {
            "description": "The organization already has a website.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "The organization already has a website.",
                        "errorCode": ErrorCodes.WEBSITE_ALREADY_EXISTS,
                    }
                }
            },
        }
    },
    "WebsiteDraftConflictException": {
        409: {
            "description": "The draft was changed elsewhere. Reload it before saving.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "The draft was changed elsewhere. Reload it before saving.",
                        "errorCode": ErrorCodes.WEBSITE_DRAFT_CONFLICT,
                    }
                }
            },
        }
    },
    "WebsiteNothingToPublishException": {
        409: {
            "description": "The draft has no changes to publish.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "The draft has no changes to publish.",
                        "errorCode": ErrorCodes.WEBSITE_NOTHING_TO_PUBLISH,
                    }
                }
            },
        }
    },
    "WebsiteVersionNotFoundException": {
        404: {
            "description": "The website version was not found.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "The website version was not found.",
                        "errorCode": ErrorCodes.WEBSITE_VERSION_NOT_FOUND,
                    }
                }
            },
        }
    },
    "WebsiteContentTooLargeException": {
        413: {
            "description": "The website content is larger than the allowed size.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "The website content is larger than the allowed size.",
                        "errorCode": ErrorCodes.WEBSITE_CONTENT_TOO_LARGE,
                    }
                }
            },
        }
    },
    "WebsiteContentNotAllowedException": {
        400: {
            "description": "The website content contains scripts or event handlers, which are not allowed.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "The website content contains scripts or event handlers, which are not allowed.",
                        "errorCode": ErrorCodes.WEBSITE_CONTENT_NOT_ALLOWED,
                    }
                }
            },
        }
    },
    "WebsiteAssetTypeNotAllowedException": {
        400: {
            "description": "Use a JPEG, PNG or WebP image.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "Use a JPEG, PNG or WebP image.",
                        "errorCode": ErrorCodes.WEBSITE_ASSET_TYPE_NOT_ALLOWED,
                    }
                }
            },
        }
    },
    "WebsiteAssetTooLargeException": {
        413: {
            "description": "The image is larger than the allowed size.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "The image is larger than the allowed size.",
                        "errorCode": ErrorCodes.WEBSITE_ASSET_TOO_LARGE,
                    }
                }
            },
        }
    },
    "WebsiteAssetEmptyException": {
        400: {
            "description": "The image is empty.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "The image is empty.",
                        "errorCode": ErrorCodes.WEBSITE_ASSET_EMPTY,
                    }
                }
            },
        }
    },
    "PublicSiteNotFoundException": {
        404: {
            "description": "There is no website at this address.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "There is no website at this address.",
                        "errorCode": ErrorCodes.PUBLIC_SITE_NOT_FOUND,
                    }
                }
            },
        }
    },
    "PublicSiteNotPublishedException": {
        404: {
            "description": "This website has not been published yet.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "This website has not been published yet.",
                        "errorCode": ErrorCodes.PUBLIC_SITE_NOT_PUBLISHED,
                    }
                }
            },
        }
    },
    "PublicSiteAssetNotFoundException": {
        404: {
            "description": "The image was not found.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "The image was not found.",
                        "errorCode": ErrorCodes.PUBLIC_SITE_ASSET_NOT_FOUND,
                    }
                }
            },
        }
    },
    "WebsiteOrganizationRequiredException": {
        400: {
            "description": "Choose the organization whose website to manage.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "Choose the organization whose website to manage.",
                        "errorCode": ErrorCodes.WEBSITE_ORGANIZATION_REQUIRED,
                    }
                }
            },
        }
    },
}
