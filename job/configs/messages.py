# Error Messages
ERROR_MESSAGES = {
    'SOCIAL_EMAIL_EXISTS': 'The social account email you just linked already exists. Please log in using a different account.',
    'EMAIL_REQUIRED': 'Email is required for registration',
    'INVALID_PLATFORM': 'Invalid platform.',
    'CONFIRM_PASSWORD_MISMATCH': 'Password confirmation does not match.',
    'CURRENT_PASSWORD_INCORRECT': 'Current password is incorrect.',
    'CODE_REQUIRED': 'Code is required.',
    'TOKEN_REQUIRED': 'Token is required.',
    'EMAIL_EXISTS': 'Email already exists.',
    'COMPANY_NAME_EXISTS': 'Company name already exists.',
    'COMPANY_EMAIL_EXISTS': 'Company email already exists.',
    'COMPANY_PHONE_EXISTS': 'Company phone number already exists.',
    'COMPANY_TAX_CODE_EXISTS': 'Company tax code already exists.',
    'INVALID_EMAIL': 'Invalid email address.',
    'ACCOUNT_DISABLED': 'Your account has been disabled. Please contact our customer support team. ',
    'INCORRECT_PASSWORD': 'Incorrect password.',
    'LOGIN_ERROR': 'An error occurred during login.',
    'ACCOUNT_DEACTIVATED': 'The account associated with this email has been disabled or no longer exists. Please contact support for assistance.',
    'INVALID_EMAIL_VERIFICATION': 'Sorry, the email verification link is invalid.',
    'EMAIL_VERIFICATION_EXPIRED': 'Sorry, the email verification link has expired.',
    'PASSWORD_RESET_EMAIL_COOLDOWN': 'You recently requested a password reset email. Please check your inbox or wait 2 minutes before trying again.',
    'EMAIL_NOT_REGISTERED': 'This email is not registered. Please sign up to join MyJob.',
    'INVALID_PASSWORD_RESET_LINK': 'Sorry, the password reset link is invalid.',
    'PASSWORD_RESET_LINK_EXPIRED': 'Sorry, the password reset link has expired.',
    'INVALID_PASSWORD_RESET_CODE': 'Invalid password reset code.',
    'PASSWORD_RESET_CODE_EXPIRED': 'Password reset code has expired.',
    'CLOUDINARY_UPLOAD_ERROR': 'Something went wrong when upload image to cloudinary',
    'MAXIMUM_IMAGES':'Maximum of 15 images allowed.',
    'MAXIMUM_CERTIFICATE': 'Maximum of 10 certificates allowed.',
    'MAXIMUM_EXPERIENCE': 'Maximum of 10 experiences allowed.',
    'MAXIMUM_EDUCATION': 'Maximum of 10 education records allowed.',
    'MAXIMUM_LANGUAGE': 'Maximum of 10 languages allowed.',
    'MAXIMUM_ADVANCED': 'Maximum of 15 advanced skills allowed.',
    'MAX_ACTIVE_JOB_NOTIFICATIONS': 'Maximum of 3 active job notifications allowed.',
    'PHONE_REQUIRED': 'Phone number is required.',
    'INVALID_PHONE': 'Invalid phone number.',
    'USER_DOESNT_HAVE_JOB_SEEKER_PROFILE': "User doesn't have job_seeker_profile."
}

# Success Messages
SUCCESS_MESSAGES = {
    'EMAIL_VERIFIED': 'Email has been successfully verified.',
    'NOTIFICATION_DELETED': 'Notification has been deleted.',
    'CHANGES_SAVED': 'Changes have been saved successfully.',
}

# System Messages
SYSTEM_MESSAGES = {
    'WELCOME_TITLE': 'Welcome!',
    'WELCOME_JOBSEEKER': 'Welcome to MyJob! Get ready to explore and experience our system to find your dream job.',
    'WELCOME_EMPLOYER': 'Welcome to MyJob! A fast and convenient recruitment system to help you find the right talent for your company.',
}

# Application Status Messages
APPLICATION_STATUS_MESSAGES = {
    'STATUS_UPDATED': 'Your application for the position "{job_name}" has been updated to "{status}".',
}

# Mail Messages
MAIL_MESSAGES = {
    'EMAIL_VERIFICATION_SUBJECT': 'Email Verification',
    'PASSWORD_RESET_SUBJECT': 'Password Reset',
    'ACCOUNT_DISABLED_SUBJECT': 'Notice: Your account has been disabled',
    'JOB_NAME_SUBJECT': ['Job {job_name}', 'and {total_result} more jobs', 'for you'],
    'PASSWORD_RESET_CODE': "{code} is your MyJob account password reset verification code.",
    'JOB_NOTIFICATION_CANCEL_NO_SETTINGS': 'Send job notification email to {to_email} cancel. Due to not setting up job notifications',
    'JOB_NOTIFICATION_CANCEL_NO_JOBS': "Send job notification email to {to_email} cancel. Can't find any suitable job",
    'JOB_NOTIFICATION_FOUND': "We found {total_result} jobs that match your preferences.",
}

# Notification Messages
NOTIFICATION_MESSAGES = {
    'NO_NOTIFICATIONS': 'No notifications available.',
    'DELETE_CONFIRMATION': 'Are you sure you want to delete?',
    'CANNOT_UNDO': 'This action cannot be undone!',
    'APPLICANT_APPLICATION': 'Applicant {full_name} - {email}',
    'JOB_APPLICATION_SUBMITTED': 'Applied for position "{job_name}"',
    'JOB_POSTING_REQUEST': 'Request to review job posting "{job_post_title}"',
    'SYSTEM_NOTIFICATION': 'System notification',
    'JOB_STATUS_CHANGE': 'Job posting "{job_name}" has been updated to status "{status}"',
    'DOWNLOAD_APP_MESSAGE': 'Message from {company_name}: Job search application and website. With {company_name}, you can find jobs that match your needs and experience in just minutes. Download the app here: Android: {link_google_play}; iOS: {link_appstore}. Start your journey to your dream job with {company_name}!',
    'RESUME_SAVED': 'Your resume has been saved.',
    'RESUME_UNSAVED': 'Your resume has been unsaved.',
    'FOLLOW_NOTIFICATION': 'Started following you.',
    'UNFOLLOW_NOTIFICATION': 'Stopped following you.'
}
