import { useState } from 'react'
import { loadStripe } from '@stripe/stripe-js'
import { Elements, PaymentElement, useStripe, useElements } from '@stripe/react-stripe-js'
import { apiRequest } from '../lib/queryClient'
import { Link } from 'react-router-dom'

if (!import.meta.env.VITE_STRIPE_PUBLIC_KEY) {
  throw new Error('Missing required Stripe key: VITE_STRIPE_PUBLIC_KEY')
}
const stripePromise = loadStripe(import.meta.env.VITE_STRIPE_PUBLIC_KEY)

interface SubscribeFormProps {
  clientSecret: string
}

function SubscribeForm({ clientSecret }: SubscribeFormProps) {
  const stripe = useStripe()
  const elements = useElements()
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [success, setSuccess] = useState(false)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError(null)

    if (!stripe || !elements) {
      return
    }

    setIsLoading(true)

    const { error } = await stripe.confirmPayment({
      elements,
      confirmParams: {
        return_url: window.location.origin + '/',
      },
    })

    if (error) {
      setError(error.message || 'An error occurred')
    } else {
      setSuccess(true)
    }

    setIsLoading(false)
  }

  if (success) {
    return (
      <div className="bg-surface border border-border rounded-xl p-8 text-center">
        <div className="w-16 h-16 bg-green-500/20 rounded-full flex items-center justify-center mx-auto mb-4">
          <span className="text-green-400 text-2xl">✓</span>
        </div>
        <h3 className="text-xl font-semibold text-white mb-2">Welcome to Dream Machine Pro!</h3>
        <p className="text-text-muted mb-6">
          Your subscription is now active. Enjoy unlimited AI art generation!
        </p>
        <Link
          to="/"
          className="inline-flex px-6 py-3 bg-gradient-to-r from-primary to-accent text-white font-medium rounded-lg hover:opacity-90 transition-opacity"
        >
          Start Creating
        </Link>
      </div>
    )
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      <div className="bg-surface border border-border rounded-xl p-6">
        <PaymentElement />
      </div>
      
      {error && (
        <div className="bg-red-500/10 border border-red-500/20 rounded-xl p-4">
          <p className="text-red-400 text-sm">{error}</p>
        </div>
      )}
      
      <button
        type="submit"
        disabled={!stripe || isLoading}
        className="w-full px-6 py-4 bg-gradient-to-r from-primary to-accent text-white font-semibold rounded-xl hover:opacity-90 transition-opacity disabled:opacity-50"
      >
        {isLoading ? (
          <div className="flex items-center justify-center space-x-2">
            <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
            <span>Processing...</span>
          </div>
        ) : (
          'Subscribe to Pro - $9.97/month'
        )}
      </button>
    </form>
  )
}

function Subscribe() {
  const [clientSecret, setClientSecret] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const handleSubscribe = async () => {
    setIsLoading(true)
    setError(null)
    
    try {
      const data = await apiRequest('POST', '/api/create-subscription')
      setClientSecret(data.clientSecret)
    } catch (err: any) {
      setError(err.message || 'Failed to create subscription')
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <header className="bg-surface border-b border-border">
        <div className="max-w-4xl mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            <Link to="/" className="flex items-center space-x-3">
              <div className="w-8 h-8 bg-gradient-to-r from-primary to-accent rounded-lg flex items-center justify-center">
                <span className="text-white font-bold text-sm">✨</span>
              </div>
              <h1 className="text-xl font-bold text-white">Dream Machine</h1>
            </Link>
            <Link
              to="/"
              className="px-4 py-2 text-sm font-medium text-text-muted hover:text-white transition-colors"
            >
              Back to Dashboard
            </Link>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-2xl mx-auto px-6 py-12">
        <div className="text-center mb-12">
          <h1 className="text-4xl font-bold text-white mb-4">
            Upgrade to
            <span className="block bg-gradient-to-r from-primary to-accent bg-clip-text text-transparent">
              Dream Machine Pro
            </span>
          </h1>
          <p className="text-xl text-text-muted">
            Unlock unlimited AI art generation and premium features
          </p>
        </div>

        {/* Pricing Card */}
        <div className="bg-gradient-to-b from-primary/10 to-accent/10 border border-primary/20 rounded-2xl p-8 mb-8">
          <div className="text-center mb-6">
            <div className="text-4xl font-bold text-white mb-2">
              $9.97<span className="text-lg text-text-muted font-normal">/month</span>
            </div>
            <p className="text-text-muted">Cancel anytime</p>
          </div>
          
          <div className="space-y-4 mb-8">
            <div className="flex items-center text-white">
              <span className="w-5 h-5 bg-green-500 rounded-full flex items-center justify-center mr-3">
                <span className="text-xs text-white">✓</span>
              </span>
              <span>Unlimited image generations</span>
            </div>
            <div className="flex items-center text-white">
              <span className="w-5 h-5 bg-green-500 rounded-full flex items-center justify-center mr-3">
                <span className="text-xs text-white">✓</span>
              </span>
              <span>Priority processing queue</span>
            </div>
            <div className="flex items-center text-white">
              <span className="w-5 h-5 bg-green-500 rounded-full flex items-center justify-center mr-3">
                <span className="text-xs text-white">✓</span>
              </span>
              <span>Full gallery storage</span>
            </div>
            <div className="flex items-center text-white">
              <span className="w-5 h-5 bg-green-500 rounded-full flex items-center justify-center mr-3">
                <span className="text-xs text-white">✓</span>
              </span>
              <span>Advanced editing features</span>
            </div>
            <div className="flex items-center text-white">
              <span className="w-5 h-5 bg-green-500 rounded-full flex items-center justify-center mr-3">
                <span className="text-xs text-white">✓</span>
              </span>
              <span>Commercial usage rights</span>
            </div>
          </div>
          
          {!clientSecret ? (
            <div>
              {error && (
                <div className="bg-red-500/10 border border-red-500/20 rounded-xl p-4 mb-4">
                  <p className="text-red-400 text-sm">{error}</p>
                </div>
              )}
              
              <button
                onClick={handleSubscribe}
                disabled={isLoading}
                className="w-full px-6 py-4 bg-gradient-to-r from-primary to-accent text-white font-semibold rounded-xl hover:opacity-90 transition-opacity disabled:opacity-50"
              >
                {isLoading ? (
                  <div className="flex items-center justify-center space-x-2">
                    <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                    <span>Loading...</span>
                  </div>
                ) : (
                  'Continue to Payment'
                )}
              </button>
            </div>
          ) : (
            <Elements 
              stripe={stripePromise} 
              options={{ 
                clientSecret,
                appearance: {
                  theme: 'night',
                  variables: {
                    colorPrimary: '#6366f1',
                    colorBackground: '#111111',
                    colorText: '#ffffff',
                    colorDanger: '#ef4444',
                    fontFamily: 'system-ui, -apple-system, sans-serif',
                  },
                },
              }}
            >
              <SubscribeForm clientSecret={clientSecret} />
            </Elements>
          )}
        </div>

        {/* Security Notice */}
        <div className="bg-surface border border-border rounded-xl p-6 text-center">
          <div className="flex items-center justify-center space-x-2 mb-2">
            <span className="text-green-400">🔒</span>
            <span className="text-sm font-medium text-white">Secure Payment</span>
          </div>
          <p className="text-text-muted text-sm">
            Your payment information is encrypted and secure. Powered by Stripe.
          </p>
        </div>
      </main>
    </div>
  )
}

export default Subscribe