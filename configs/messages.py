# Error Messages
ERROR_MESSAGES = {
    'SOCIAL_EMAIL_EXISTS': 'The email for the social account you just linked already exists. Please sign in with another account.',
    'EMAIL_REQUIRED': 'Email is required for registration',
    'INVALID_PLATFORM': 'The platform is invalid.',
    'INVALID_ROLE': 'The account type is invalid.',
    'CONFIRM_PASSWORD_MISMATCH': 'The confirmation password is incorrect.',
    'CURRENT_PASSWORD_INCORRECT': 'The current password is incorrect.',
    'CODE_REQUIRED': 'code is required.',
    'TOKEN_REQUIRED': 'token is required.',
    'EMAIL_EXISTS': 'Email already exists.',
    'COMPANY_NAME_EXISTS': 'Company name already exists.',
    'COMPANY_EMAIL_EXISTS': 'Company email already exists.',
    'COMPANY_PHONE_EXISTS': 'Company phone number already exists.',
    'COMPANY_TAX_CODE_EXISTS': 'Company tax code already exists.',
    'INVALID_EMAIL': 'Email is invalid.',
    'ACCOUNT_DISABLED': 'Your account has been disabled. Please contact our customer support team. ',
    'EMAIL_VERIFICATION_REQUIRED': 'Please verify your email address before signing in.',
    'INCORRECT_PASSWORD': 'The password is incorrect.',
    'LOGIN_ERROR': 'An error occurred during login.',
    'ACCOUNT_DEACTIVATED': 'The account for this email has been disabled or no longer exists. Please contact our customer support team for assistance.',
    'INVALID_EMAIL_VERIFICATION': 'Sorry, this email verification link appears to be invalid.',
    'EMAIL_VERIFICATION_EXPIRED': 'Sorry, this email verification link has expired.',
    'PASSWORD_RESET_EMAIL_COOLDOWN': 'You recently requested a password reset email. Please check your inbox or wait 2 minutes before trying again.',
    'EMAIL_NOT_REGISTERED': 'This email has not been used yet. Please register to join MyJob.',
    'EMAIL_VERIFICATION_SEND_FAILED': 'We could not send the verification email right now. Please try again in a moment.',
    'INVALID_PASSWORD_RESET_LINK': 'Sorry, this password reset confirmation link appears to be invalid.',
    'PASSWORD_RESET_LINK_EXPIRED': 'Sorry, this password reset confirmation link has expired.',
    'INVALID_PASSWORD_RESET_CODE': 'The password reset confirmation code is invalid.',
    'PASSWORD_RESET_CODE_EXPIRED': 'The password reset confirmation code has expired.',
    'CLOUDINARY_UPLOAD_ERROR': 'Something went wrong when upload image to cloudinary',
    'MAXIMUM_IMAGES': 'Maximum 15 images',
    'MAXIMUM_CERTIFICATE': 'Maximum 10 certificate entries',
    'MAXIMUM_EXPERIENCE': 'Maximum 10 experience entries',
    'MAXIMUM_EDUCATION': 'Maximum 10 education entries',
    'MAXIMUM_LANGUAGE': 'Maximum 10 language entries',
    'MAXIMUM_ADVANCED': 'Maximum 15 professional skill entries',
    'MAX_ACTIVE_JOB_NOTIFICATIONS': 'Maximum 3 active job notifications',
    'PHONE_REQUIRED': 'Phone number is required',
    'INVALID_PHONE': 'Phone number is invalid',
    'USER_DOESNT_HAVE_JOB_SEEKER_PROFILE': "User doesn't have job_seeker_profile."
}

# Success Messages
SUCCESS_MESSAGES = {
    'EMAIL_VERIFIED': 'Email has been verified.',
    'EMAIL_ALREADY_VERIFIED': 'This email address is already verified. You can log in now.',
    'VERIFICATION_EMAIL_SENT': 'Verification email has been sent.',
    'NOTIFICATION_DELETED': 'Notification has been deleted.',
    'CHANGES_SAVED': 'Changes have been saved.',
}

# System Messages
SYSTEM_MESSAGES = {
    'WELCOME_TITLE': 'Welcome!',
    'WELCOME_JOBSEEKER': 'Welcome to MyJob! Get ready to explore our system and find your dream job.',
    'WELCOME_EMPLOYER': 'Welcome to MyJob! A fast and convenient job referral system to help you find talent for your company.',
}

# Application Status Messages
APPLICATION_STATUS_MESSAGES = {
    'STATUS_UPDATED': 'Your application for "{job_name}" has been updated to "{status}"',
}

# Mail Messages
MAIL_MESSAGES = {
    'EMAIL_VERIFICATION_SUBJECT': 'Email verification',
    'PASSWORD_RESET_SUBJECT': 'Reset password',
    'ACCOUNT_DISABLED_SUBJECT': 'Notification: Your account has been disabled',
    'JOB_NAME_SUBJECT': ['Job {job_name}', 'and {total_result} other jobs', 'for you'],
    'PASSWORD_RESET_CODE': "{code} is your MyJob password reset confirmation code",
    'JOB_NOTIFICATION_CANCEL_NO_SETTINGS': 'Send job notification email to {to_email} cancel. Due to not setting up job notifications',
    'JOB_NOTIFICATION_CANCEL_NO_JOBS': "Send job notification email to {to_email} cancel. Can't find any suitable job",
    'JOB_NOTIFICATION_FOUND': "We found {total_result} jobs that match your request.",
}

# Notification Messages
NOTIFICATION_MESSAGES = {
    'NO_NOTIFICATIONS': 'No notifications.',
    'DELETE_CONFIRMATION': 'Are you sure you want to delete this?',
    'CANNOT_UNDO': 'This action cannot be undone!',
    'APPLICANT_APPLICATION': 'Applicant {full_name} - {email}',
    'JOB_APPLICATION_SUBMITTED': 'Applied for "{job_name}"',
    'JOB_POSTING_REQUEST': 'Request to browse job posting "{job_post_title}"',
    'SYSTEM_NOTIFICATION': 'System notification',
    'JOB_STATUS_CHANGE': 'Job posting "{job_name}" has been moved to "{status}"',
    'DOWNLOAD_APP_MESSAGE': 'This message was sent from {company_name}, a job referral application and website. With {company_name}, you can find jobs that match your needs and experience in just a few minutes. To download the app, use the following links: Android: {link_google_play}; iOS: {link_appstore}. Start exploring and find your dream job with {company_name}!',
    'RESUME_SAVED': 'Your resume has been saved',
    'RESUME_UNSAVED': 'Your resume has been unsaved',
    'FOLLOW_NOTIFICATION': 'Followed you',
    'UNFOLLOW_NOTIFICATION': 'Unfollowed you'
}
