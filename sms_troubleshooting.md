# SMS Integration Troubleshooting Guide

## Current Status
✅ Webhook URL working: `https://d41a9054-904e-440e-a062-f26113ed636f-00-3533qbz6gnm69.janeway.replit.dev/webhook/sms/sms-magic-door-42`
✅ AI bot responding to webhook calls
✅ Telnyx API key configured
✅ Phone number: +1-336-360-9590

## Issue: SMS not reaching webhook

**FOUND THE PROBLEM**: Your screenshot shows you need to authenticate the API for outbound messages.

## IMMEDIATE FIX NEEDED:

### 1. CRITICAL: Check API Key Permissions
You have an active API key, but it might not have messaging permissions enabled.

**On your current API Keys screen:**
1. Click the **pencil/edit icon** next to your active API key
2. Look for **Permissions** or **Scopes** settings
3. Make sure these are enabled:
   - ✅ **Messaging** (or SMS/MMS)
   - ✅ **Send Messages**
   - ✅ **Receive Messages**
4. Save the changes

**Alternative: Create new API key**
1. Click **"Create API Key"** button
2. When creating it, make sure to enable **Messaging permissions**
3. Copy the new key and update your TELNYX_API_KEY secret here

### 2. Check These Checkboxes
In your current screen, make sure you check:
- ✅ **Enable MMS fallback** (so images can be sent back)
- ✅ **Enable MMS transcoding** (so images from users work)

Then click **Next** to continue.

### 3. Check Telnyx Messaging Profile
1. Go to your Telnyx dashboard
2. Navigate to "Messaging" → "Messaging Profiles"
3. Find your messaging profile (the one you just created)
4. Click "Edit" or "Configure"
5. Make sure these settings are correct:

**Inbound Settings:**
- **Webhook URL**: `https://d41a9054-904e-440e-a062-f26113ed636f-00-3533qbz6gnm69.janeway.replit.dev/webhook/sms/sms-magic-door-42`
- **HTTP Method**: POST
- **Format**: JSON

### 2. Check Phone Number Assignment
1. In Telnyx dashboard, go to "Numbers" → "My Numbers"
2. Find +1-336-360-9590
3. Make sure it's assigned to the correct messaging profile
4. The status should be "Active"

### 3. Test SMS Delivery
Try texting the number with a simple message like:
- "test"
- "help" 
- "hello"

### 4. Check Telnyx Logs
1. In Telnyx dashboard, look for "Logs" or "Message Logs"
2. See if your message appears there
3. If it shows an error, that will tell us what's wrong

## Quick Test
Text **"help"** to **+1-336-360-9590** 

If working, you should see logs in the console here showing the webhook received your message.

## Need Help?
If still not working, check what you see in Telnyx logs and let me know what error appears.