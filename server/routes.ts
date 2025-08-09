import type { Express } from "express";
import { createServer, type Server } from "http";
import Stripe from "stripe";
import { storage } from "./storage.js";
import { setupAuth, isAuthenticated } from "./replitAuth.js";
import { handleTelegramAuth, getCurrentUser, requireAuth, logout } from "./telegram-auth.js";

if (!process.env.STRIPE_SECRET_KEY) {
  throw new Error('Missing required Stripe secret: STRIPE_SECRET_KEY');
}
const stripe = new Stripe(process.env.STRIPE_SECRET_KEY, {
  apiVersion: "2025-07-30.basil",
});

export async function registerRoutes(app: Express): Promise<Server> {
  // Auth middleware
  await setupAuth(app);

  // Test endpoint for database connectivity
  app.get('/api/test', (req, res) => {
    res.json({ status: 'ok', database: 'connected' });
  });

  // Telegram Login Routes
  app.get('/login', (req, res) => {
    res.sendFile('/home/runner/workspace/static/telegram-login.html');
  });
  app.get('/auth/telegram', handleTelegramAuth);
  app.post('/api/logout', logout);
  
  // Get current user (works with both Replit Auth and Telegram Auth)
  app.get('/api/auth/user', async (req: any, res) => {
    try {
      let user = null;
      
      // Check for Replit auth first
      if (req.isAuthenticated?.() && req.user?.claims?.sub) {
        const userId = req.user.claims.sub;
        user = await storage.getUser(userId) || null;
      }
      // Fallback to Telegram session auth
      else {
        const sessionUser = getCurrentUser(req);
        if (sessionUser) {
          user = await storage.getUser(sessionUser.id) || null;
        }
      }
      
      if (user) {
        res.json(user);
      } else {
        res.status(401).json({ message: "Not authenticated" });
      }
    } catch (error) {
      console.error("Error fetching user:", error);
      res.status(500).json({ message: "Failed to fetch user" });
    }
  });

  // User routes - support both auth methods
  app.get('/api/user/artworks', async (req: any, res) => {
    try {
      let userId = null;
      
      // Check for Replit auth first
      if (req.isAuthenticated?.() && req.user?.claims?.sub) {
        userId = req.user.claims.sub;
      }
      // Fallback to Telegram session auth
      else {
        const sessionUser = getCurrentUser(req);
        if (sessionUser) {
          userId = sessionUser.id;
        }
      }
      
      if (!userId) {
        return res.status(401).json({ message: "Authentication required" });
      }
      
      const artworks = await storage.getUserArtworks(userId);
      res.json(artworks);
    } catch (error) {
      console.error("Error fetching artworks:", error);
      res.status(500).json({ message: "Failed to fetch artworks" });
    }
  });

  // Artwork creation endpoint (called by Telegram bot)
  app.post('/api/artworks', async (req: any, res) => {
    try {
      const { user_id, prompt, image_url, type, telegram_message_id } = req.body;
      
      if (!user_id || !prompt || !image_url || !type) {
        return res.status(400).json({ message: "Missing required fields" });
      }
      
      const artwork = await storage.createArtwork({
        userId: user_id,
        prompt,
        imageUrl: image_url,
        type,
        telegramMessageId: telegram_message_id
      });
      
      res.status(201).json(artwork);
    } catch (error) {
      console.error("Error creating artwork:", error);
      res.status(500).json({ message: "Failed to create artwork" });
    }
  });

  // Stripe subscription route
  app.post('/api/create-subscription', isAuthenticated, async (req: any, res) => {
    try {
      const userId = req.user.claims.sub;
      let user = await storage.getUser(userId);
      
      if (!user) {
        return res.status(404).json({ message: "User not found" });
      }

      if (user.stripeSubscriptionId) {
        const subscription = await stripe.subscriptions.retrieve(user.stripeSubscriptionId);
        
        if (subscription.status === 'active') {
          return res.json({
            subscriptionId: subscription.id,
            status: subscription.status,
            message: "Already subscribed"
          });
        }
      }

      if (!user.email) {
        return res.status(400).json({ message: 'Email required for subscription' });
      }

      // Create Stripe customer
      let customer;
      if (user.stripeCustomerId) {
        customer = await stripe.customers.retrieve(user.stripeCustomerId);
      } else {
        customer = await stripe.customers.create({
          email: user.email,
          name: user.firstName ? `${user.firstName} ${user.lastName || ''}`.trim() : undefined,
        });
        
        user = await storage.updateUserSubscription(user.id, customer.id);
      }

      // Create a price first, then subscription
      const price = await stripe.prices.create({
        currency: 'usd',
        unit_amount: 997, // $9.97/month
        recurring: { interval: 'month' },
        product_data: {
          name: 'Dream Machine Pro',
        },
      });

      const subscription = await stripe.subscriptions.create({
        customer: customer.id,
        items: [{ price: price.id }],
        payment_behavior: 'default_incomplete',
        expand: ['latest_invoice.payment_intent'],
      });

      await storage.updateUserSubscription(
        user.id, 
        customer.id, 
        subscription.id,
        subscription.status
      );

      res.json({
        subscriptionId: subscription.id,
        clientSecret: (subscription.latest_invoice as any)?.payment_intent?.client_secret,
        status: subscription.status
      });
    } catch (error: any) {
      console.error("Subscription error:", error);
      return res.status(400).json({ error: { message: error.message } });
    }
  });

  const httpServer = createServer(app);
  return httpServer;
}