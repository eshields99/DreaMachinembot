import crypto from 'crypto';
import type { Request, Response } from 'express';
import { storage } from './storage.js';

const BOT_TOKEN = process.env.TG_BOT_TOKEN || "8446882375:AAF_FBtWe5zwbHYmzGi3DAtPXE93DVTh6vE";

/**
 * Telegram Login Widget authentication
 * Verifies the data hash and creates/links user account
 */
export async function handleTelegramAuth(req: Request, res: Response) {
  try {
    const { id, first_name, last_name, username, photo_url, auth_date, hash } = req.query;

    // Validate required fields
    if (!id || !hash || !auth_date) {
      return res.status(400).json({ error: 'Missing required Telegram auth data' });
    }

    // Verify the hash
    const authData = {
      id: id as string,
      first_name: first_name as string || '',
      last_name: last_name as string || '',
      username: username as string || '',
      photo_url: photo_url as string || '',
      auth_date: auth_date as string
    };

    if (!verifyTelegramAuth(authData, hash as string)) {
      return res.status(401).json({ error: 'Invalid Telegram authentication' });
    }

    // Check if auth is recent (within 24 hours)
    const authTimestamp = parseInt(auth_date as string);
    const now = Math.floor(Date.now() / 1000);
    if (now - authTimestamp > 86400) {
      return res.status(401).json({ error: 'Authentication expired' });
    }

    // Create or get user account
    const telegramId = id as string;
    let user = await storage.getUserByTelegram(telegramId);

    if (!user) {
      // Create new user
      user = await storage.upsertUser({
        telegramId,
        firstName: first_name as string || '',
        lastName: last_name as string || '',
        profileImageUrl: photo_url as string || '',
      });
    }

    // Set session
    (req.session as any).user = {
      id: user.id,
      telegramId: user.telegramId,
      firstName: user.firstName,
      lastName: user.lastName,
      profileImageUrl: user.profileImageUrl,
    };

    // Redirect to dashboard
    res.redirect('/dashboard');
  } catch (error) {
    console.error('Telegram auth error:', error);
    res.status(500).json({ error: 'Authentication failed' });
  }
}

/**
 * Verify Telegram auth data hash
 */
function verifyTelegramAuth(authData: any, receivedHash: string): boolean {
  // Create data check string
  const dataCheckArr = Object.keys(authData)
    .filter(key => key !== 'hash')
    .sort()
    .map(key => `${key}=${authData[key]}`)
    .join('\n');

  // Create secret key from bot token
  const secretKey = crypto.createHash('sha256').update(BOT_TOKEN).digest();

  // Calculate HMAC
  const expectedHash = crypto
    .createHmac('sha256', secretKey)
    .update(dataCheckArr)
    .digest('hex');

  return expectedHash === receivedHash;
}

/**
 * Get current user from session
 */
export function getCurrentUser(req: Request): any {
  return (req.session as any)?.user || null;
}

/**
 * Middleware to require authentication
 */
export function requireAuth(req: Request, res: Response, next: Function) {
  const user = getCurrentUser(req);
  if (!user) {
    return res.status(401).json({ error: 'Authentication required' });
  }
  next();
}

/**
 * Logout user
 */
export function logout(req: Request, res: Response) {
  req.session.destroy((err) => {
    if (err) {
      console.error('Logout error:', err);
      return res.status(500).json({ error: 'Logout failed' });
    }
    res.json({ success: true });
  });
}