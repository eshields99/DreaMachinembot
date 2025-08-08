# Overview

Flux AI Telegram Bot is a comprehensive AI-powered image service that integrates Telegram Bot API with Black Forest Labs' Flux APIs. The bot supports dual functionality: users can send images with text prompts for AI-powered editing via Flux Kontext API, or send text-only prompts for generating new images via Flux Pro API. The application is built as a FastAPI web service with webhook-based Telegram integration and includes a web dashboard for bot management.

# Recent Changes

## January 2025
- Added dual functionality: image editing (Flux Kontext) + image generation (Flux Pro)
- Implemented intelligent message routing based on content type
- Enhanced help system with examples for both editing and generation
- Added Flux Pro 1.1 API integration for 6x faster text-to-image generation
- Improved error handling and user feedback messages
- Updated bot description and capabilities documentation
- Added reply-to-edit feature: users can reply to generated images with edit prompts
- Created Dream Machine web application with dark iOS-style interface
- Implemented user authentication and subscription management with Stripe
- Built PostgreSQL database with user profiles and artwork gallery
- Added beautiful landing page and dashboard for managing AI art collections
- **FIXED: Telegram bot restored to full functionality (January 8, 2025)**
  - Resolved import errors and port conflicts
  - Bot now runs on port 5000 with proper webhook configuration
  - All AI image generation and editing features working correctly
- **NEW: SMS/iMessage Integration via Telnyx (January 8, 2025)**
  - Added complete SMS functionality with same AI capabilities as Telegram
  - Supports both text-to-image generation and image editing via SMS/MMS
  - Telnyx webhook integration for receiving messages and media
  - Dedicated SMS health endpoint and configuration
  - Phone number configured: +1-336-360-9590
  - Webhook URL: https://d41a9054-904e-440e-a062-f26113ed636f-00-3533qbz6gnm69.janeway.replit.dev/webhook/sms/sms-magic-door-42
  - **READY: Users can now text +1-336-360-9590 for AI image generation and editing**

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## FastAPI Web Application
The core architecture is built around FastAPI, providing both webhook endpoints for Telegram integration and a web dashboard for bot management. The application uses async/await patterns throughout for handling concurrent requests and long-running API calls.

## Telegram Bot Integration
The bot uses aiogram library for Telegram API interactions with webhook-based message handling. When users send photos with captions, the bot downloads the image, converts it to base64, and forwards it to the AI service. The webhook endpoint validates requests and processes incoming messages asynchronously.

## AI Image Processing Pipeline
The system integrates with multiple Black Forest Labs APIs:

### Image Editing (Flux Kontext Pro)
1. Downloading images from Telegram's file servers
2. Converting images to base64 encoding
3. Submitting requests to Flux Kontext API with prompts and images
4. Polling for results with configurable retry logic
5. Sending edited images back to users

### Image Generation (Flux Pro 1.1)
1. Processing text-only prompts from users
2. Submitting requests to Flux Pro API for text-to-image generation
3. Polling for results with optimized performance (6x faster)
4. Sending generated images back to users

Both pipelines feature intelligent message routing, content safety filtering with adjustable tolerance, and comprehensive error handling. The system also supports reply-to-edit functionality, allowing users to reply to any bot-generated image with an edit prompt to further refine it using Flux Kontext.

## Async HTTP Client Architecture
All external API calls use httpx AsyncClient with proper timeout handling. The application maintains separate client sessions for Telegram API calls and BFL API interactions, with different timeout configurations for different operation types.

## Configuration Management
Environment-based configuration system supports deployment flexibility across different platforms (Railway, Render, local development). Critical settings include bot tokens, API keys, webhook secrets, and configurable API endpoints.

## Web Dashboard
A Bootstrap-based web interface provides bot status monitoring and webhook configuration tools. The dashboard displays bot information, connection status, and provides utilities for webhook management.

# External Dependencies

## Telegram Bot API
Primary integration for receiving user messages and images, and sending responses. Uses both webhook endpoints for real-time message handling and direct API calls for file downloads and message sending.

## Black Forest Labs APIs

### Flux Kontext Pro API
Core AI service for image editing and processing. Handles base64-encoded images with text prompts for context-aware editing. Features character consistency, local editing, and style reference capabilities.

### Flux Pro 1.1 API  
High-performance text-to-image generation service. Delivers 6x faster generation compared to previous models with enhanced image quality and prompt adherence. Supports configurable aspect ratios and output formats.

Both APIs require authentication via API key and feature polling-based result retrieval with comprehensive error handling and content safety filtering.

## HTTP Client (httpx)
Async HTTP client library for all external API communications, with comprehensive timeout and error handling for reliable service integration.

## Web Framework Stack
- FastAPI for REST API and webhook endpoints
- Jinja2Templates for HTML templating
- StaticFiles for serving CSS and client-side assets
- Bootstrap 5 and Bootstrap Icons for responsive UI components

## Python Libraries
- aiogram for Telegram Bot API wrapper
- python-dotenv for environment variable management
- uvicorn as ASGI server for production deployment