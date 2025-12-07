# Postpone Request Notification System

## Overview
Implemented a complete notification system for postpone requests between cleaners and employers.

## How It Works

### 1. When Cleaner Requests Postpone
- Cleaner submits postpone request with new date
- Application status changes to `postpone_requested`
- Request appears in employer's inbox with "Postpone Requested" badge
- Employer can see the requested postpone date
- Notification count increases for employer

### 2. When Employer Approves Postpone
- Employer clicks "Agree" button in inbox
- Application status changes to `postponed`
- Notification sent to cleaner: "Your postpone request for '{job_title}' has been approved. New date: {date}"
- Task appears in cleaner's "Postponed Tasks" section
- Notification count increases for cleaner

### 3. When Employer Rejects Postpone
- Employer clicks "Disagree" button in inbox
- Application status changes to `declined`
- Postponed date is cleared
- Notification sent to cleaner: "Your postpone request for '{job_title}' has been rejected."
- Task appears in cleaner's "Declined" section
- Notification count increases for cleaner

## Changes Made

### Backend (app.py)

1. **respond_postpone route**
   - Added notification creation for both approve and reject actions
   - Approve: Notifies cleaner with approved message and new date
   - Reject: Notifies cleaner with rejection message

2. **cleaner_tasks route**
   - Fetches notifications for cleaner
   - Marks all notifications as read when page is viewed
   - Passes notifications to template

3. **get_notification_count route**
   - For cleaners: Counts unviewed applications + unread notifications
   - For employers: Counts unviewed applications + postpone requests + unread notifications

### Frontend

1. **inbox.html**
   - Already displays postpone requests with "Agree/Disagree" buttons
   - Shows notifications section at top
   - Marks notifications as read when viewed

2. **cleaner_tasks.html**
   - Added notifications section at top of page
   - Shows notification icon, message, and timestamp
   - Unread notifications have blue background
   - Added CSS styling for notification cards

## User Flow

### Employer Perspective:
1. Receives postpone request → Notification badge appears
2. Opens inbox → Sees postpone request with date and Agree/Disagree buttons
3. Clicks Agree or Disagree → Cleaner is notified
4. Notification badge clears after viewing

### Cleaner Perspective:
1. Submits postpone request → Waits for response
2. Employer responds → Notification badge appears
3. Opens Cleaner Tasks → Sees notification about approval/rejection
4. If approved → Task moves to "Postponed" section
5. If rejected → Task moves to "Declined" section
6. Notification badge clears after viewing

## Database
No new tables needed - uses existing Notification table created earlier.

## Testing
1. As cleaner, request postpone for an accepted task
2. As employer, check inbox - should see postpone request
3. Approve or reject the request
4. As cleaner, check notification badge and cleaner tasks
5. Verify notification appears and task is in correct section
