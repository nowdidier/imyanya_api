"""
Imyanya Recruitment System - Part of Imyanya Platform

Author: Bui Khanh Huy
Email: khuy220@gmail.com
Copyright (c) 2023 Bui Khanh Huy

License: MIT License
See the LICENSE file in the project root for full license information.
"""

# Error Messages
ERROR_MESSAGES = {
    'SOCIAL_EMAIL_EXISTS': 'The email from the social media account you just linked already exists; please log in with a different account.',
    'EMAIL_REQUIRED': 'Email is required for registration.',
    'INVALID_PLATFORM': 'Invalid platform.',
    'CONFIRM_PASSWORD_MISMATCH': 'Confirmation password does not match.',
    'CURRENT_PASSWORD_INCORRECT': 'Current password is incorrect.',
    'CODE_REQUIRED': 'Verification code is required.',
    'TOKEN_REQUIRED': 'Token is required.',
    'EMAIL_EXISTS': 'Email already exists.',
    'COMPANY_NAME_EXISTS': 'Company name already exists.',
    'COMPANY_EMAIL_EXISTS': 'Company email already exists.',
    'COMPANY_PHONE_EXISTS': 'Company phone number already exists.',
    'COMPANY_TAX_CODE_EXISTS': 'Company tax code already exists.',
    'INVALID_EMAIL': 'Incorrect email format.',
    'ACCOUNT_DISABLED': 'Your account has been disabled. Please contact our customer support.',
    'INCORRECT_PASSWORD': 'Incorrect password.',
    'LOGIN_ERROR': 'An error occurred during the login process.',
    'ACCOUNT_DEACTIVATED': 'The account associated with this email has been deactivated or no longer exists. Please contact customer support for assistance.',
    'INVALID_EMAIL_VERIFICATION': 'Unfortunately, it seems the email verification link is invalid.',
    'EMAIL_VERIFICATION_EXPIRED': 'Unfortunately, it seems the email verification link has expired.',
    'PASSWORD_RESET_EMAIL_COOLDOWN': 'You have recently requested a password reset email. Please check your inbox or wait 2 minutes to try again.',
    'EMAIL_NOT_REGISTERED': 'This email is not registered yet; please sign up for Imyanya.',
    'INVALID_PASSWORD_RESET_LINK': 'Unfortunately, it seems the password reset link is invalid.',
    'PASSWORD_RESET_LINK_EXPIRED': 'Unfortunately, it seems the password reset link has expired.',
    'INVALID_PASSWORD_RESET_CODE': 'Invalid password reset code.',
    'PASSWORD_RESET_CODE_EXPIRED': 'Password reset code has expired.',
    'CLOUDINARY_UPLOAD_ERROR': 'Something went wrong while uploading the image to Cloudinary.',
    'MAXIMUM_IMAGES': 'Maximum of 15 images allowed.',
    'MAXIMUM_CERTIFICATE': 'Maximum of 10 certificate entries.',
    'MAXIMUM_EXPERIENCE': 'Maximum of 10 experience entries.',
    'MAXIMUM_EDUCATION': 'Maximum of 10 education entries.',
    'MAXIMUM_LANGUAGE': 'Maximum of 10 language entries.',
    'MAXIMUM_ADVANCED': 'Maximum of 15 specialized skill entries.',
    'MAX_ACTIVE_JOB_NOTIFICATIONS': 'A maximum of 3 job notifications can be active.',
    'PHONE_REQUIRED': 'Phone number is required.',
    'INVALID_PHONE': 'Invalid phone number.',
    'USER_DOESNT_HAVE_JOB_SEEKER_PROFILE': "User doesn't have a job seeker profile."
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
    'WELCOME_JOBSEEKER': 'Welcome to Imyanya! Get ready to explore and experience our system to find your dream job.',
    'WELCOME_EMPLOYER': 'Welcome to Imyanya! A fast and convenient job introduction system to find the best talent for your company!',
}

# Application Status Messages
APPLICATION_STATUS_MESSAGES = {
    'STATUS_UPDATED': 'Your application for the position "{job_name}" has been updated to "{status}".',
}

# Mail Messages
MAIL_MESSAGES = {
    'EMAIL_VERIFICATION_SUBJECT': 'Email Verification',
    'PASSWORD_RESET_SUBJECT': 'Reset Your Password',
    'ACCOUNT_DISABLED_SUBJECT': 'Notice: Your account has been disabled',
    'JOB_NAME_SUBJECT': ['Job: {job_name}', 'and {total_result} other jobs', 'just for you'],
    'PASSWORD_RESET_CODE': "{code} is your Imyanya account password reset verification code.",
    'JOB_NOTIFICATION_CANCEL_NO_SETTINGS': 'Sending job notification email to {to_email} canceled. Job notifications are not set up.',
    'JOB_NOTIFICATION_CANCEL_NO_JOBS': "Sending job notification email to {to_email} canceled. No suitable jobs found.",
    'JOB_NOTIFICATION_FOUND': "We have found {total_result} jobs matching your requirements.",
}

# Notification Messages
NOTIFICATION_MESSAGES = {
    'NO_NOTIFICATIONS': 'No notifications available.',
    'DELETE_CONFIRMATION': 'Are you sure you want to delete this?',
    'CANNOT_UNDO': 'This action cannot be undone!',
    'APPLICANT_APPLICATION': 'Applicant: {full_name} - {email}',
    'JOB_APPLICATION_SUBMITTED': 'Applied for position "{job_name}"',
    'JOB_POSTING_REQUEST': 'Request to review job posting "{job_post_title}"',
    'SYSTEM_NOTIFICATION': 'System Notification',
    'JOB_STATUS_CHANGE': 'Job posting "{job_name}" has been changed to "{status}".',
    'DOWNLOAD_APP_MESSAGE': 'Message sent from {company_name}, your job introduction app and website. With {company_name}, you can search for jobs that fit your needs and experience in just minutes. To download the app, visit: Android: {link_google_play}; iOS: {link_appstore}. Experience and find your dream job with {company_name} today!',
    'RESUME_SAVED': 'Your resume has been saved.',
    'RESUME_UNSAVED': 'Your resume has been unsaved.',
    'FOLLOW_NOTIFICATION': 'Started following you.',
    'UNFOLLOW_NOTIFICATION': 'Stopped following you.'
}