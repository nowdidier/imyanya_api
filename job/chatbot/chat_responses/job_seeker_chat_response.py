from chatbot.chat_responses.common_chat_response import CommonChatResponse


class JobSeekerChatResponse(CommonChatResponse):
    # JobSeeker Intent Constants
    WELCOME_INTENT = "WelcomeIntent"
    SEARCH_JOB_INTENT = "SearchJobIntent"
    SEARCH_COMPANY_INTENT = "SearchCompanyIntent"
    MANAGE_PROFILE_INTENT = "ManageProfileIntent"
    TRACK_APPLICATION_STATUS_INTENT = "TrackApplicationStatusIntent"
    FEEDBACK_INTENT = "FeedbackIntent"
    JOB_NOTIFICATION_INTENT = "JobNotificationIntent"
    SUPPORT_INTENT = "SupportIntent" 
    CONTACT_CONSULTANT_INTENT = "ContactConsultantIntent"
    CONTACT_CONSULTANT_INPUT_NAME_EMAIL_PHONE_INTENT = "ContactConsultant_InputName_Email_Phone_Intent"
    ACCOUNT_AND_PASSWORD_INTENT = "AccountAndPasswordIntent"
    ABOUT_US_INTENT = "AboutUsIntent"
    
    def __init__(self):
        super().__init__()

    def get_welcome_intent_response(self, params={}):
        """
        Return response with list of chip options for WelcomeIntent
        
        Args:
            params (dict): Dictionary of parameters

        Returns:
            dict: Response with list of chip options
        """
        return {
            "fulfillmentMessages": [
                self._get_text_response_component(
                    text=[
                        f"Hello! I am the job search assistant for {self.app_name}. How can I help you?"
                    ]
                ),
                {
                    "payload": {
                        "richContent": [
                            [
                                self._get_suggestion_chip_response_component(
                                    options=[
                                        {
                                            "text": "Search jobs",
                                            "icon_url": self.chatbot_icons["job_seeker_search_job"]
                                        },
                                        {
                                            "text": "Search companies",
                                            "icon_url": self.chatbot_icons["job_seeker_search_company"]
                                        },
                                        {
                                            "text": "Manage profile",
                                            "icon_url": self.chatbot_icons["job_seeker_manage_profile"]
                                        },
                                        {
                                            "text": "Track application status",
                                            "icon_url": self.chatbot_icons["job_seeker_track_application_status"]
                                        },
                                        {
                                            "text": "Get job notifications",
                                            "icon_url": self.chatbot_icons["common_notification"]
                                        },
                                        {
                                            "text": "Ratings and feedback",
                                            "icon_url": self.chatbot_icons["common_feedback"]},
                                        {
                                            "text": "Support", "icon_url": self.chatbot_icons["common_support"]
                                        },
                                        {
                                            "text": "About us",
                                            "icon_url": self.chatbot_icons["common_about_us"]
                                        },
                                    ]
                                )
                            ]
                        ]
                    }
                },
                self._get_text_response_component(
                    text=[
                        "What would you like help with? 😊"
                    ]
                )
            ]
        }

    def get_search_job_intent_response(self, params={}):
        """
        Return response for SearchJobIntent
        
        Args:
            params (dict): Dictionary of parameters
                search_job_link: str - link to search job page

        Returns:
            dict: Response with list of chip options
        """

        return {
            "fulfillmentMessages": [
                self._get_text_response_component(
                    text=[
                        "You can click the button below to search for suitable jobs. 🥳"
                    ]
                ),
                {
                    "payload": {
                        "richContent": [
                            [
                                self._get_suggestion_chip_response_component(
                                    options=[
                                        {
                                            "text": "Go to job search page",
                                            "icon_url": self.chatbot_icons["job_seeker_search_job"],
                                            "link": params.get("search_job_link", "")
                                        }
                                    ]
                                )
                            ]
                        ]
                    }
                },
                self._get_text_response_component(
                    text=[
                        "Is there anything else I can help you with? 🤗"
                    ]
                ),
                {
                    "payload": {
                        "richContent": [
                            [
                                self._get_suggestion_chip_response_component(
                                    options=[
                                        {
                                            "text": "Search companies",
                                            "icon_url": self.chatbot_icons["job_seeker_search_company"]
                                        },
                                        {
                                            "text": "Manage profile",
                                            "icon_url": self.chatbot_icons["job_seeker_manage_profile"]},
                                        {
                                            "text": "Track application status",
                                            "icon_url": self.chatbot_icons["job_seeker_track_application_status"]
                                        },
                                        {
                                            "text": "Get job notifications",
                                            "icon_url": self.chatbot_icons["common_notification"]
                                        },
                                        {
                                            "text": "Ratings and feedback",
                                            "icon_url": self.chatbot_icons["common_feedback"]
                                        },
                                        {
                                            "text": "Support",
                                            "icon_url": self.chatbot_icons["common_support"]
                                        },
                                        {
                                            "text": "About us",
                                            "icon_url": self.chatbot_icons["common_about_us"]
                                        },
                                    ]
                                )
                            ]
                        ]
                    }
                }
            ]
        }

    def get_search_company_intent_response(self, params={}):
        """
        Return response for SearchCompanyIntent
        
        Args:
            params (dict): Dictionary of parameters
                search_company_link: str - link to search company page

        Returns:
            dict: Response with list of chip options
        """
        return {
            "fulfillmentMessages": [
                self._get_text_response_component(
                    text=[
                        "You can click the button below to search for suitable companies. 🥳"
                    ]
                ),
                {
                    "payload": {
                        "richContent": [
                            [
                                self._get_suggestion_chip_response_component(
                                    options=[
                                        {
                                            "text": "Go to company search page",
                                            "icon_url": self.chatbot_icons["job_seeker_search_company"],
                                            "link": params.get("search_company_link", "")
                                        }
                                    ]
                                )
                            ]
                        ]
                    }
                },
                self._get_text_response_component(
                    text=["Is there anything else I can help you with? 🤗"]
                ),
                {
                    "payload": {
                        "richContent": [
                            [
                                self._get_suggestion_chip_response_component(
                                    options=[
                                        {
                                            "text": "Search jobs",
                                            "icon_url": self.chatbot_icons["job_seeker_search_job"]
                                        },
                                        {
                                            "text": "Manage profile",
                                            "icon_url": self.chatbot_icons["job_seeker_manage_profile"]
                                        },
                                        {
                                            "text": "Track application status",
                                            "icon_url": self.chatbot_icons["job_seeker_track_application_status"]
                                        },
                                        {
                                            "text": "Get job notifications",
                                            "icon_url": self.chatbot_icons["common_notification"]
                                        },
                                        {
                                            "text": "Ratings and feedback",
                                            "icon_url": self.chatbot_icons["common_feedback"]
                                        },
                                        {
                                            "text": "Support",
                                            "icon_url": self.chatbot_icons["common_support"]
                                        },
                                        {
                                            "text": "About us",
                                            "icon_url": self.chatbot_icons["common_about_us"]
                                        }
                                    ]
                                )
                            ]
                        ]
                    }
                }
            ]
        }

    def get_manage_profile_intent_response(self, params={}):
        """
        Return response for ManageProfileIntent
        
        Args:
            params (dict): Dictionary of parameters
                manage_profile_link: str - link to manage profile page
                online_profile_link: str - link to online profile page
                login_link: str - link to login page
        Returns:
            dict: Response with list of chip options
        """
        return {
            "fulfillmentMessages": [
                self._get_text_response_component(
                    text=["You can click the button below to open your profile management page. 🥳"]
                ),
                {
                    "payload": {
                        "richContent": [
                            [
                                self._get_suggestion_chip_response_component(
                                    options=[
                                        {
                                            "text": "Manage all profiles",
                                            "icon_url": self.chatbot_icons["job_seeker_manage_all_profile"],
                                            "link": params.get("manage_profile_link", "")
                                        },
                                    ]
                                )
                            ]
                        ]
                    }
                },
                self._get_text_response_component(
                    text=[
                        f"Click the button below to view and update your {self.app_name} profile!"
                    ]
                ),
                {
                    "payload": {
                        "richContent": [
                            [
                                self._get_suggestion_chip_response_component(
                                    options=[
                                        {
                                            "text": f"Go to {self.app_name} profile update page",
                                            "icon_url": self.chatbot_icons["job_seeker_myjob_profile"],
                                            "link": params.get("online_profile_link", "")
                                        }
                                    ]
                                )
                            ]
                        ]
                    }
                },
                self._get_text_response_component(
                    text=[
                        f"The {self.app_name} profile is the default profile created when you register an account at {self.app_name}."
                    ]
                ),
                self._get_text_response_component(
                    text=[
                        "To manage your profile, please log in first.",
                        f"If you are not logged in, click the login button below to continue. After logging in, you can manage your profile. 😊"
                    ]
                ),
                {
                    "payload": {
                        "richContent": [
                            [
                                self._get_suggestion_chip_response_component(
                                    options=[
                                        {
                                            "text": "Log in",
                                            "icon_url": self.chatbot_icons["common_login"],
                                            "link": params.get("login_link", "")
                                        }
                                    ]
                                )
                            ]
                        ]
                    }
                }
            ]
        }

    def get_track_application_status_intent_response(self, params={}):
        """
        Return response for TrackApplicationStatusIntent
        
        Args:
            params (dict): Dictionary of parameters
                track_application_status_link: str - link to track application status page
                login_link: str - link to login page

        Returns:
            dict: Response with list of chip options
        """
        return {
            "fulfillmentMessages": [
                self._get_text_response_component(
                    text=[
                        "You can click the button below to view all jobs you have applied for. 🥳"
                    ]
                ),
                {
                    "payload": {
                        "richContent": [
                            [
                                self._get_suggestion_chip_response_component(
                                    options=[
                                        {
                                            "text": "Go to applied jobs page",
                                            "icon_url": self.chatbot_icons["job_seeker_track_application_status"],
                                            "link": params.get("track_application_status_link", "")
                                        }
                                    ]
                                )
                            ]
                        ]
                    }
                },
                self._get_text_response_component(
                    text=[
                        "To view all jobs you have applied for, please log in first.",
                        f"If you are not logged in, click the login button below to continue. After logging in, you can view all jobs you have applied for. 😊"
                    ]
                ),
                {
                    "payload": {
                        "richContent": [
                            [
                                self._get_suggestion_chip_response_component(
                                    options=[
                                        {
                                            "text": "Log in",
                                            "icon_url": self.chatbot_icons["common_login"],
                                            "link": params.get("login_link", "")
                                        }
                                    ]
                                )
                            ]
                        ]
                    }
                }
            ]
        }

    def get_feedback_intent_response(self, params={}):
        """
        Return response for FeedbackIntent
        
        Args:
            params (dict): Dictionary of parameters
                reference_image_url: str - link to reference image

        Returns:
            dict: Response with list of chip options
        """
        return {
            "fulfillmentMessages": [
                self._get_text_response_component(
                    text=[
                        f'You can click the "Feedback" button in the lower-left corner to rate and send feedback about {self.app_name}!'
                    ]
                ),
                {
                    "payload": {
                        "richContent": [
                            [
                                self._get_image_response_component(
                                    image_url=params.get("reference_image_url", ""),
                                    accessibility_text="Description image"
                                )
                            ]
                        ]
                    }
                },
                self._get_text_response_component(
                    text=[
                        "To rate and send feedback, please log in first.",
                        f"If you are not logged in, click the login button below to continue. After logging in, you can share your feedback about {self.app_name}. 😊"
                    ]
                ),
                {
                    "payload": {
                        "richContent": [
                            [
                                self._get_suggestion_chip_response_component(
                                    options=[
                                        {
                                            "text": "Log in",
                                            "icon_url": self.chatbot_icons["common_login"],
                                            "link": params.get("login_link", "")
                                        }
                                    ]
                                )
                            ]
                        ]
                    }
                }
            ]
        }

    def get_job_notification_intent_response(self, params={}):
        """
        Return response for JobNotificationIntent
        
        Args:
            params (dict): Dictionary of parameters
                job_notification_link: str - link to job notification page
                login_link: str - link to login page
        Returns:
            dict: Response with list of chip options
        """
        return {
            "fulfillmentMessages": [
                self._get_text_response_component(
                    text=[
                        f"You can click the button below to view, create, update, or delete your job notifications. 🥳"
                    ]
                ),
                {
                    "payload": {
                        "richContent": [
                            [
                                self._get_suggestion_chip_response_component(
                                    options=[
                                        {
                                            "text": "Go to job notifications page",
                                            "icon_url": self.chatbot_icons["common_notification"],
                                            "link": params.get("job_notification_link", "")
                                        }
                                    ]
                                )
                            ]
                        ]
                    }
                },
                self._get_text_response_component(
                    text=[
                        "To manage your job notifications, please log in first.",
                        f"If you are not logged in, click the login button below to continue. After logging in, you can manage your job notifications. 😊"
                    ]
                ),
                {
                    "payload": {
                        "richContent": [
                            [
                                self._get_suggestion_chip_response_component(
                                    options=[
                                        {
                                            "text": "Log in",
                                            "icon_url": self.chatbot_icons["common_login"],
                                            "link": params.get("login_link", "")
                                        }
                                    ]
                                )
                            ]
                        ]
                    }
                }
            ]
        }

    def get_support_intent_response(self, params={}):
        """
        Return response for SupportIntent
        
        Args:
            params (dict): Dictionary of parameters
                faq_link: str - link to faq page
                how_to_use_link: str - link to how to use page
        """
        return {
            "fulfillmentMessages": [
                self._get_text_response_component(
                    text=[
                        "How can I help you? Please tell me what issue you are having. 😊"
                    ]
                ),
                {
                    "payload": {
                        "richContent": [
                            [
                                self._get_suggestion_chip_response_component(
                                    options=[
                                        {
                                            "text": "Account & Password",
                                            "icon_url": self.chatbot_icons["common_account_and_password"]
                                        },
                                        {
                                            "text": "FAQ",
                                            "icon_url": self.chatbot_icons["common_faq"],
                                            "link": params.get("faq_link", "")
                                        },
                                        {
                                            "text": "User guide",
                                            "icon_url": self.chatbot_icons["common_how_to_use"],
                                            "link": params.get("how_to_use_link", "")
                                        },
                                        {
                                            "text": "Contact an advisor directly",
                                            "icon_url": self.chatbot_icons["common_chat_with_us"]
                                        }
                                    ]
                                )
                            ]
                        ]
                    }
                }
            ]
        }

    def get_contact_consultant_intent_response(self, params={}):
        """
        Return response for ContactConsultantIntent
        
        Args:
            params (dict): Dictionary of parameters
                name: str - name of the contact consultant
                email: str - email of the contact consultant
                phone: str - phone of the contact consultant

        Returns:
            dict: Response with list of chip options
        """
        return {
            "fulfillmentMessages": [
                self._get_text_response_component(
                    text=[
                        "To help our advisor support you better, please provide a few details. 😊",
                        "First, please tell me your name.",
                    ]
                )
            ]
        }

    def get_contact_consultant_input_name_email_phone_intent_response(self, params={}):
        """
        Return response for ContactConsultant_InputName_Email_Phone_Intent
        
        Args:
            params (dict): Dictionary of parameters
                name: str - name of the contact consultant
                email: str - email of the contact consultant
                phone: str - phone of the contact consultant

        Returns:
            dict: Response with list of chip options
        """
        return {
            "fulfillmentMessages": [
                {
                    "payload": {
                        "richContent": [
                            [
                                self._get_description_response_component(
                                    title="ℹ️ Your contact information",
                                    text=[
                                        "➤ Name: " + params.get("name", ""),
                                        "➤ Email: " + params.get("email", ""),
                                        "➤ Phone number: " + params.get("phone", ""),
                                    ]
                                )
                            ]
                        ]
                    }
                },
                self._get_text_response_component(
                    text=[
                        "Thank you very much! Our advisor will contact you as soon as possible."
                    ]
                )
            ]
        }

    def get_account_and_password_intent_response(self, params={}):
        """
        Return response for AccountAndPasswordIntent
        
        Args:
            params (dict): Dictionary of parameters
                account_and_password_link: str - link to account and password page
                faq_link: str - link to faq page
                how_to_use_link: str - link to how to use page
        """
        return {
            "fulfillmentMessages": [
                {
                    "text": {
                        "text": [
                            "Click the button below to open your account and password page. 😊"
                        ]
                    }
                },
                {
                    "payload": {
                        "richContent": [
                            [
                                self._get_suggestion_chip_response_component(
                                    options=[
                                        {
                                            "text": "Go to account and password page",
                                            "icon_url": self.chatbot_icons["common_account_and_password"],
                                            "link": params.get("account_and_password_link", "")
                                        }
                                    ]
                                )
                            ]
                        ]
                    }
                },
                self._get_text_response_component(
                    text=[
                        f"Do you still need {self.app_name} to help with anything else? Feel free to share with me. 🤗"
                    ]
                ),
                {
                    "payload": {
                        "richContent": [
                            [
                                self._get_suggestion_chip_response_component(
                                    options=[
                                        {
                                            "text": "FAQ",
                                            "icon_url": self.chatbot_icons["common_faq"],
                                            "link": params.get("faq_link", "")
                                        },
                                        {
                                            "text": "User guide",
                                            "icon_url": self.chatbot_icons["common_how_to_use"],
                                            "link": params.get("how_to_use_link", "")
                                        },
                                        {
                                            "text": "Contact an advisor directly",
                                            "icon_url": self.chatbot_icons["common_chat_with_us"]
                                        }
                                    ]
                                )
                            ]
                        ]
                    }
                }
            ]
        }

    def get_about_us_intent_response(self, params={}):
        """
        Return response for AboutUsIntent
        
        Args:
            params (dict): Dictionary of parameters
                about_us_company_count: str - number of companies
                about_us_job_count: str - number of jobs
                about_us_candidate_count: str - number of candidates
                about_us_satisfaction_rate: str - satisfaction rate
                about_us_matching_rate: str - matching rate
                about_us_image_url: str - image url
                about_us_action_link: str - action link
                search_company_link: str - link to search company page
                search_job_link: str - link to search job page
                google_play_download_app_link: str - link to google play download app
                app_store_download_app_link: str - link to app store download app
                about_us_contact_info: list[str] - contact info
                facebook_link: str - link to facebook
                linkedin_link: str - link to linkedin
                youtube_link: str - link to youtube
                instagram_link: str - link to instagram
                privacy_policy_link: str - link to privacy policy
                terms_of_use_link: str - link to terms of use
                intellectual_property_link: str - link to intellectual property
        Returns:
            dict: Response with list of chip options
        """
        return {
            "fulfillmentMessages": [
                self._get_text_response_component(
                    text=[
                        f"🌟 WELCOME TO {self.app_name.upper()} 🌟",
                        f'{self.app_name} - A recruitment and job information channel for every business and candidate. ',
                        'We believe we bring "HOPE" to businesses searching for talent and candidates searching for career opportunities.',
                        f'With two systems, a website for employers and an application for job seekers, {self.app_name} delivers fresh and engaging experiences, connects talent with their career goals, and helps businesses build strong teams.'
                    ]
                ),
                {
                    "payload": {
                        "richContent": [
                            [
                                self._get_info_response_component(
                                    title="Choose the right job - Take the right path",
                                    subtitle="Discover jobs that match your career direction, with details about job requirements, work environment, and growth opportunities at each company.",
                                    image_url=self.chatbot_icons.get("job_seeker_about_us_target_1", ""),
                                ),
                                self._get_info_response_component(
                                    title="Create CV & Profile",
                                    subtitle="Build a professional application profile with smart CV tools. Optimize your profile with attractive CV templates for each industry.",
                                    image_url=self.chatbot_icons.get("job_seeker_about_us_target_2", "")
                                ),
                                self._get_info_response_component(
                                    title="Jobs around you",
                                    subtitle="Find ideal job opportunities nearby. Smart location features suggest suitable jobs close to where you live.",
                                    image_url=self.chatbot_icons.get("job_seeker_about_us_target_3", "")
                                ),
                                self._get_info_response_component(
                                    title="Job notifications anytime",
                                    subtitle="Do not miss opportunities with smart notifications. Get instant updates about new jobs that match your skills.",
                                    image_url=self.chatbot_icons.get("job_seeker_about_us_target_4", "")
                                )
                            ]
                        ]
                    }
                },
                {
                    "payload": {
                        "richContent": [
                            [
                                self._get_description_response_component(
                                    title=f"💫 {self.app_name.upper()} - IMPRESSIVE NUMBERS:",
                                    text=[
                                        f"🏢 {params.get('about_us_company_count', '')} partner businesses",
                                        f"💼 {params.get('about_us_job_count', '')} jobs each year",
                                        f"👥 {params.get('about_us_candidate_count', '')} trusted candidates",
                                        f"🌟 {params.get('about_us_satisfaction_rate', '')} satisfaction rate",
                                        f"🎯 {params.get('about_us_matching_rate', '')} highest job matching rate in the market"
                                    ]
                                )
                            ],
                            [
                                self._get_image_response_component(
                                    image_url=params.get("about_us_image_url", ""),
                                    accessibility_text="Alt image"
                                ),
                                self._get_info_response_component(
                                    title="🏆 OUTSTANDING ACHIEVEMENTS",
                                    subtitle=[
                                        f"Number 1 in recruitment in Vietnam",
                                        f"Discover millions of attractive job opportunities and shape your future career at {self.app_name}!"
                                    ],
                                    action_link=params.get("about_us_action_link", "")
                                ),
                                self._get_suggestion_chip_response_component(
                                    options=[
                                        {
                                            "text": "Featured companies",
                                            "link": params.get("search_company_link", "")
                                        },
                                        {
                                            "text": "Hot jobs",
                                            "link": params.get("search_job_link", "")
                                        },
                                        {
                                            "text": "Download on Google Play",
                                            "link": params.get("google_play_download_app_link", "")
                                        },
                                        {
                                            "text": "Download on the App Store",
                                            "link": params.get("app_store_download_app_link", "")
                                        }
                                    ]
                                )
                            ]
                        ]
                    }
                },
                {
                    "payload": {
                        "richContent": [
                            [
                                self._get_description_response_component(
                                    title="📞 CONTACT INFORMATION:",
                                    text=params.get("about_us_contact_info", "")
                                )
                            ],
                            [
                                self._get_info_response_component(
                                    title="CONNECT WITH US",
                                    subtitle=f"Follow {self.app_name} on social media platforms to get the latest updates about the job market and career opportunities!",
                                    image_url=self.chatbot_icons.get("common_social", "")
                                ),
                                self._get_suggestion_chip_response_component(
                                    options=[
                                        {
                                            "text": "Facebook",
                                            "icon_url": self.chatbot_icons.get("common_social_facebook", ""),
                                            "link": params.get("facebook_link", "")
                                        },
                                        {
                                            "text": "LinkedIn",
                                            "icon_url": self.chatbot_icons.get("common_social_linkedin", ""),
                                            "link": params.get("linkedin_link", "")
                                        },
                                        {
                                            "text": "Youtube",
                                            "icon_url": self.chatbot_icons.get("common_social_youtube", ""),
                                            "link": params.get("youtube_link", "")
                                        },
                                        {
                                            "text": "Instagram",
                                            "icon_url": self.chatbot_icons.get("common_social_instagram", ""),
                                            "link": params.get("instagram_link", "")
                                        }
                                    ]
                                )
                            ],
                            [
                                self._get_info_response_component(
                                    title="POLICIES & TERMS",
                                    subtitle=f"{self.app_name} is committed to protecting user rights and information. Please read the policies carefully before using the service.",
                                    image_url=self.chatbot_icons.get("common_privacy_policy", "")
                                ),
                                self._get_suggestion_chip_response_component(
                                    options=[
                                        {
                                            "text": "Privacy policy",
                                            "link": params.get("privacy_policy_link", "")
                                        },
                                        {
                                            "text": "Terms of use",
                                            "link": params.get("terms_of_use_link", "")
                                        },
                                        {
                                            "text": "Intellectual property rights",
                                            "link": params.get("intellectual_property_link", "")
                                        }
                                    ]
                                )
                            ]
                        ]
                    }
                }
            ]
        }
