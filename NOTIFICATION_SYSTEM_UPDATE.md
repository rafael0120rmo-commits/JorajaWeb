# Notification System Update

## Changes Made

### 1. Added `is_viewed` field to JobApplication model
- New boolean field to track if a notification has been viewed
- Default value: False

### 2. Updated Notification Count Logic
- **For Cleaners**: Counts unviewed pending job offers
- **For Job Posters**: Counts unviewed pending applications
- Notification badge only shows count of unviewed items

### 3. Updated Routes to Mark Notifications as Viewed

#### inbox() route
- Marks all pending applications as viewed when job poster opens inbox
- Notification badge will clear after viewing

#### cleaner_tasks() route
- Marks all pending job offers as viewed when cleaner opens their tasks page
- Notification badge will clear after viewing

#### chats() route
- Marks admin chat messages as read when chats page is opened
- Chat notification badge updates based on unread messages

#### chat() route (already existed)
- Marks all messages from other user as read when chat is opened
- Marks chat as not new

### 4. How It Works

**For Job Notifications:**
1. New application created → `is_viewed = False`
2. User opens inbox/cleaner_tasks → `is_viewed = True`
3. Notification badge disappears

**For Chat Notifications:**
1. New message received → `is_read = False`
2. User opens chat → `is_read = True`
3. Chat notification badge updates

## Database Migration

Run the migration script to add the new column to existing database:

```bash
python add_is_viewed_column.py
```

This will add the `is_viewed` column to the `job_application` table with default value False.

## Testing

1. **Test Job Notifications:**
   - Apply for a job or hire a cleaner
   - Check notification badge appears
   - Open inbox/cleaner_tasks
   - Verify badge disappears

2. **Test Chat Notifications:**
   - Send a message in a chat
   - Check chat notification badge appears
   - Open chats page or specific chat
   - Verify badge updates/disappears
