import { useState } from 'react'

function Landing() {
  const [phoneNumber, setPhoneNumber] = useState('')
  const [isLoading, setIsLoading] = useState(false)

  const handleGetStarted = () => {
    // For now, redirect to login since we're using Telegram for testing
    window.location.href = '/api/login'
  }

  return (
    <div className="min-h-screen bg-gradient-to-b from-background to-surface">
      {/* Header */}
      <header className="px-6 py-4">
        <div className="flex items-center justify-between max-w-6xl mx-auto">
          <div className="flex items-center space-x-2">
            <div className="w-8 h-8 bg-gradient-to-r from-primary to-accent rounded-lg flex items-center justify-center">
              <span className="text-white font-bold text-sm">✨</span>
            </div>
            <span className="text-xl font-semibold text-white">Dream Machine</span>
          </div>
          <button
            onClick={handleGetStarted}
            className="px-4 py-2 text-sm font-medium text-white bg-surface border border-border rounded-lg hover:bg-surface-2 transition-colors"
          >
            Sign In
          </button>
        </div>
      </header>

      {/* Hero Section */}
      <section className="px-6 py-20">
        <div className="max-w-4xl mx-auto text-center">
          <h1 className="text-5xl md:text-6xl font-bold text-white mb-6">
            Create Amazing
            <span className="block bg-gradient-to-r from-primary to-accent bg-clip-text text-transparent">
              AI Art
            </span>
          </h1>
          <p className="text-xl text-text-muted mb-8 max-w-2xl mx-auto">
            Transform your ideas into stunning artwork with the power of AI. 
            Get 5 free generations, then unlock unlimited creativity.
          </p>
          
          <div className="flex flex-col sm:flex-row gap-4 justify-center items-center">
            <button
              onClick={handleGetStarted}
              disabled={isLoading}
              className="px-8 py-4 bg-gradient-to-r from-primary to-accent text-white font-semibold rounded-xl hover:opacity-90 transition-opacity disabled:opacity-50 min-w-[200px]"
            >
              {isLoading ? (
                <div className="flex items-center justify-center space-x-2">
                  <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                  <span>Loading...</span>
                </div>
              ) : (
                'Get Started Free'
              )}
            </button>
            <div className="text-sm text-text-muted">
              5 free generations • No credit card required
            </div>
          </div>
        </div>
      </section>

      {/* Features */}
      <section className="px-6 py-16">
        <div className="max-w-6xl mx-auto">
          <h2 className="text-3xl font-bold text-center text-white mb-12">How It Works</h2>
          <div className="grid md:grid-cols-3 gap-8">
            <div className="text-center">
              <div className="w-16 h-16 bg-gradient-to-r from-primary to-accent rounded-2xl flex items-center justify-center mx-auto mb-4">
                <span className="text-2xl">💭</span>
              </div>
              <h3 className="text-xl font-semibold text-white mb-2">Describe Your Vision</h3>
              <p className="text-text-muted">Simply describe what you want to create or upload an image to edit</p>
            </div>
            <div className="text-center">
              <div className="w-16 h-16 bg-gradient-to-r from-primary to-accent rounded-2xl flex items-center justify-center mx-auto mb-4">
                <span className="text-2xl">🎨</span>
              </div>
              <h3 className="text-xl font-semibold text-white mb-2">AI Creates Magic</h3>
              <p className="text-text-muted">Our advanced AI transforms your ideas into stunning artwork in seconds</p>
            </div>
            <div className="text-center">
              <div className="w-16 h-16 bg-gradient-to-r from-primary to-accent rounded-2xl flex items-center justify-center mx-auto mb-4">
                <span className="text-2xl">📱</span>
              </div>
              <h3 className="text-xl font-semibold text-white mb-2">Save & Share</h3>
              <p className="text-text-muted">Download your creations and share them with the world</p>
            </div>
          </div>
        </div>
      </section>

      {/* Pricing Preview */}
      <section className="px-6 py-16">
        <div className="max-w-4xl mx-auto">
          <h2 className="text-3xl font-bold text-center text-white mb-12">Simple Pricing</h2>
          <div className="grid md:grid-cols-2 gap-8">
            <div className="bg-surface border border-border rounded-2xl p-8">
              <h3 className="text-2xl font-bold text-white mb-2">Free</h3>
              <div className="text-3xl font-bold text-white mb-4">$0<span className="text-sm text-text-muted font-normal">/month</span></div>
              <ul className="space-y-3 mb-8">
                <li className="flex items-center text-text-muted">
                  <span className="w-5 h-5 bg-green-500 rounded-full flex items-center justify-center mr-3">
                    <span className="text-xs text-white">✓</span>
                  </span>
                  5 image generations
                </li>
                <li className="flex items-center text-text-muted">
                  <span className="w-5 h-5 bg-green-500 rounded-full flex items-center justify-center mr-3">
                    <span className="text-xs text-white">✓</span>
                  </span>
                  Text to image
                </li>
                <li className="flex items-center text-text-muted">
                  <span className="w-5 h-5 bg-green-500 rounded-full flex items-center justify-center mr-3">
                    <span className="text-xs text-white">✓</span>
                  </span>
                  Image editing
                </li>
              </ul>
              <button
                onClick={handleGetStarted}
                className="w-full px-6 py-3 bg-surface-2 border border-border text-white font-medium rounded-xl hover:bg-border transition-colors"
              >
                Get Started
              </button>
            </div>
            <div className="bg-gradient-to-b from-primary/10 to-accent/10 border border-primary/20 rounded-2xl p-8 relative">
              <div className="absolute -top-3 left-1/2 transform -translate-x-1/2">
                <span className="bg-gradient-to-r from-primary to-accent px-4 py-1 rounded-full text-xs font-medium text-white">
                  Most Popular
                </span>
              </div>
              <h3 className="text-2xl font-bold text-white mb-2">Pro</h3>
              <div className="text-3xl font-bold text-white mb-4">$9.97<span className="text-sm text-text-muted font-normal">/month</span></div>
              <ul className="space-y-3 mb-8">
                <li className="flex items-center text-white">
                  <span className="w-5 h-5 bg-green-500 rounded-full flex items-center justify-center mr-3">
                    <span className="text-xs text-white">✓</span>
                  </span>
                  Unlimited generations
                </li>
                <li className="flex items-center text-white">
                  <span className="w-5 h-5 bg-green-500 rounded-full flex items-center justify-center mr-3">
                    <span className="text-xs text-white">✓</span>
                  </span>
                  Priority processing
                </li>
                <li className="flex items-center text-white">
                  <span className="w-5 h-5 bg-green-500 rounded-full flex items-center justify-center mr-3">
                    <span className="text-xs text-white">✓</span>
                  </span>
                  All features included
                </li>
                <li className="flex items-center text-white">
                  <span className="w-5 h-5 bg-green-500 rounded-full flex items-center justify-center mr-3">
                    <span className="text-xs text-white">✓</span>
                  </span>
                  Gallery storage
                </li>
              </ul>
              <button
                onClick={handleGetStarted}
                className="w-full px-6 py-3 bg-gradient-to-r from-primary to-accent text-white font-medium rounded-xl hover:opacity-90 transition-opacity"
              >
                Upgrade to Pro
              </button>
            </div>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="px-6 py-12 border-t border-border">
        <div className="max-w-6xl mx-auto text-center text-text-muted">
          <p>&copy; 2025 Dream Machine. All rights reserved.</p>
        </div>
      </footer>
    </div>
  )
}

export default Landing