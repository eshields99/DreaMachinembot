# Overview

Flux Kontext Telegram Bot is an AI-powered image editing service that integrates Telegram Bot API with Black Forest Labs' Flux Kontext API. Users can send images with text prompts to the bot, which processes them through the Flux AI model to generate edited images. The application is built as a FastAPI web service with webhook-based Telegram integration and includes a web dashboard for bot management.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## FastAPI Web Application
The core architecture is built around FastAPI, providing both webhook endpoints for Telegram integration and a web dashboard for bot management. The application uses async/await patterns throughout for handling concurrent requests and long-running API calls.

## Telegram Bot Integration
The bot uses aiogram library for Telegram API interactions with webhook-based message handling. When users send photos with captions, the bot downloads the image, converts it to base64, and forwards it to the AI service. The webhook endpoint validates requests and processes incoming messages asynchronously.

## AI Image Processing Pipeline
The system integrates with Black Forest Labs' Flux Kontext Pro API for image editing. The pipeline involves:
1. Downloading images from Telegram's file servers
2. Converting images to base64 encoding
3. Submitting requests to the Flux API with prompts and images
4. Polling for results with configurable retry logic
5. Sending processed images back to users

## Async HTTP Client Architecture
All external API calls use httpx AsyncClient with proper timeout handling. The application maintains separate client sessions for Telegram API calls and BFL API interactions, with different timeout configurations for different operation types.

## Configuration Management
Environment-based configuration system supports deployment flexibility across different platforms (Railway, Render, local development). Critical settings include bot tokens, API keys, webhook secrets, and configurable API endpoints.

## Web Dashboard
A Bootstrap-based web interface provides bot status monitoring and webhook configuration tools. The dashboard displays bot information, connection status, and provides utilities for webhook management.

# External Dependencies

## Telegram Bot API
Primary integration for receiving user messages and images, and sending responses. Uses both webhook endpoints for real-time message handling and direct API calls for file downloads and message sending.

## Black Forest Labs Flux Kontext Pro API
Core AI service for image processing and editing. Requires API key authentication and handles base64-encoded images with text prompts. Features polling-based result retrieval with configurable retry logic.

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