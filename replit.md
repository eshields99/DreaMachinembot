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
- **NEW: Flux Krea Model Integration (January 9, 2025)**
  - Added Together AI integration with Flux Krea dev model for realistic human generation
  - Intelligent model selection: automatically uses Krea for people/faces and realistic prompts
  - Enhanced keyword detection for human subjects (person, face, portrait, etc.)
  - Support for realistic style requests (photorealistic, hyper real, professional photo)
  - Seamless integration with existing workflow - users see which model is being used
- **NEW: Kling 2.1 Video Generation via Fal AI (January 9, 2025)**
  - Added Fal AI integration with Kling 2.1 video generation model
  - Intelligent prompt detection: automatically routes video requests to Kling 2.1
  - Support for cinematic video creation with natural language prompts
  - Video generation keywords: video, film, movie, cinematic, animation, time-lapse
  - Faster and more cost-effective than Google Veo 3 (1-3 minutes processing)
- **NEW: Image-to-Video Conversion (January 9, 2025)**
  - Added Kling 2.1 image-to-video functionality via Fal AI
  - Users can reply to any generated image with video prompts to convert it
  - Intelligent detection of image-to-video requests ("turn this into a video", "animate this")
  - Seamless integration with existing reply-to-edit workflow
  - Uses Kling 2.1's ImageToVideoV2MasterRequest API for high-quality conversions
- **NEW: iOS Mobile App with Telegram Authentication (January 9, 2025)**
  - Created comprehensive React Native mobile app for viewing AI artwork gallery
  - Implemented Telegram authentication widget for seamless login experience
  - Built beautiful iOS-native dark theme interface with custom design components
  - Connected mobile app to existing web API for user artwork synchronization
  - Added user profiles, artwork management, and subscription handling in mobile interface
  - Mobile app serves as iOS-first experience for @dreamgenie_art_bot users
- **FIXED: Complete System Restoration (January 9, 2025)**
  - Telegram bot (@dreamgenie_art_bot) fully operational with all API keys configured
  - All AI models working: Flux Pro, Flux Krea for realistic humans, Flux Kontext for editing, Kling 2.1 for videos
  - Database integration restored - all user artwork automatically tracked
  - Webhook properly configured and receiving messages
  - Smart model routing functioning correctly (tested with realistic human generation)
  - Mobile app architecture complete but has web bundling dependencies to resolve

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## FastAPI Web Application
The core architecture is built around FastAPI, providing both webhook endpoints for Telegram integration and a web dashboard for bot management. The application uses async/await patterns throughout for handling concurrent requests and long-running API calls.

## Telegram Bot Integration
The bot uses aiogram library for Telegram API interactions with webhook-based message handling. When users send photos with captions, the bot downloads the image, converts it to base64, and forwards it to the AI service. The webhook endpoint validates requests and processes incoming messages asynchronously.

## AI Processing Pipeline
The system integrates with multiple AI APIs for comprehensive multimedia generation:

### Image Editing (Flux Kontext Pro)
1. Downloading images from Telegram's file servers
2. Converting images to base64 encoding
3. Submitting requests to Flux Kontext API with prompts and images
4. Polling for results with configurable retry logic
5. Sending edited images back to users

### Image Generation (Flux Pro 1.1 & Flux Krea)
1. Processing text-only prompts from users
2. Intelligent model selection based on prompt content
3. Flux Pro for general image generation (6x faster performance)
4. Flux Krea for realistic human/portrait generation (instant results)
5. Sending generated images back to users

### Video Generation (Kling 2.1 via Fal AI)
1. Detecting video-related keywords in prompts
2. Submitting requests to Fal AI with Kling 2.1 model
3. High-quality video generation with 1-3 minute processing times
4. Direct video URL delivery to users

All pipelines feature intelligent message routing, content safety filtering, and comprehensive error handling. The system supports reply-to-edit functionality and displays which AI model is being used for transparency.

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

### Flux Krea Dev Model (via Together AI)
Specialized model for realistic human and portrait generation. Accessed through Together AI's API for instant results without polling. Automatically selected when prompts contain human-related keywords (person, face, portrait) or realistic style requests (photorealistic, hyper real, professional photo).

### Kling 2.1 Video Generation (via Fal AI)
Advanced video generation model accessed through Fal AI's API. Automatically selected when prompts contain video-related keywords (video, film, movie, cinematic, animation). Generates high-quality video content with 1-3 minute processing times and supports complex scene descriptions. More cost-effective alternative to Google Veo 3.

All APIs require authentication via API key. BFL APIs feature polling-based result retrieval, Together AI provides immediate responses, and Fal AI uses async job submission with result polling. Comprehensive error handling and content safety filtering implemented across all models.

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