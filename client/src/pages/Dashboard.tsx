import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { apiRequest } from '../lib/queryClient'
import { useAuth } from '../hooks/useAuth'
import { Link } from 'react-router-dom'

interface Artwork {
  id: string
  prompt: string
  imageUrl: string
  type: 'generate' | 'edit' | 'reply_edit'
  createdAt: string
}

function Dashboard() {
  const { user } = useAuth()
  const [selectedArtwork, setSelectedArtwork] = useState<Artwork | null>(null)

  const { data: artworks = [], isLoading } = useQuery<Artwork[]>({
    queryKey: ['/api/user/artworks'],
    queryFn: () => apiRequest('GET', '/api/user/artworks'),
  })

  const isPro = user?.subscriptionStatus === 'active'
  const generationsUsed = user?.freeGenerationsUsed || 0
  const generationsLeft = Math.max(0, 5 - generationsUsed)

  const handleLogout = () => {
    window.location.href = '/api/logout'
  }

  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <header className="bg-surface border-b border-border">
        <div className="max-w-7xl mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-3">
              <div className="w-8 h-8 bg-gradient-to-r from-primary to-accent rounded-lg flex items-center justify-center">
                <span className="text-white font-bold text-sm">✨</span>
              </div>
              <h1 className="text-xl font-bold text-white">Dream Machine</h1>
            </div>
            
            <div className="flex items-center space-x-4">
              {!isPro && (
                <div className="flex items-center space-x-2">
                  <span className="text-sm text-text-muted">
                    {generationsLeft} free generations left
                  </span>
                  <Link
                    to="/subscribe"
                    className="px-4 py-2 bg-gradient-to-r from-primary to-accent text-white text-sm font-medium rounded-lg hover:opacity-90 transition-opacity"
                  >
                    Upgrade
                  </Link>
                </div>
              )}
              
              {isPro && (
                <div className="flex items-center space-x-2">
                  <span className="px-3 py-1 bg-gradient-to-r from-primary to-accent text-white text-xs font-medium rounded-full">
                    PRO
                  </span>
                  <span className="text-sm text-text-muted">Unlimited</span>
                </div>
              )}
              
              <div className="flex items-center space-x-3">
                {user?.profileImageUrl && (
                  <img
                    src={user.profileImageUrl}
                    alt="Profile"
                    className="w-8 h-8 rounded-full"
                  />
                )}
                <span className="text-sm text-white">
                  {user?.firstName || user?.email || 'User'}
                </span>
                <button
                  onClick={handleLogout}
                  className="px-3 py-1 text-xs text-text-muted hover:text-white transition-colors"
                >
                  Logout
                </button>
              </div>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-6 py-8">
        {/* Quick Actions */}
        <div className="mb-8">
          <h2 className="text-2xl font-bold text-white mb-4">Create New Art</h2>
          <div className="bg-surface border border-border rounded-xl p-6">
            <p className="text-text-muted mb-4">
              To create new artwork, use our Telegram bot. Send a text prompt to generate new images, 
              or send a photo with a caption to edit existing images.
            </p>
            <div className="flex items-center space-x-4">
              <a
                href="https://t.me/your_bot_username"
                target="_blank"
                rel="noopener noreferrer"
                className="px-6 py-3 bg-gradient-to-r from-primary to-accent text-white font-medium rounded-lg hover:opacity-90 transition-opacity"
              >
                Open Telegram Bot
              </a>
              <div className="text-sm text-text-muted">
                All your creations will appear here automatically
              </div>
            </div>
          </div>
        </div>

        {/* Gallery */}
        <div className="mb-8">
          <div className="flex items-center justify-between mb-6">
            <h2 className="text-2xl font-bold text-white">Your Gallery</h2>
            <div className="text-sm text-text-muted">
              {artworks.length} {artworks.length === 1 ? 'artwork' : 'artworks'}
            </div>
          </div>

          {isLoading ? (
            <div className="flex items-center justify-center py-12">
              <div className="w-8 h-8 border-2 border-primary border-t-transparent rounded-full animate-spin"></div>
            </div>
          ) : artworks.length === 0 ? (
            <div className="bg-surface border border-border rounded-xl p-12 text-center">
              <div className="w-16 h-16 bg-surface-2 rounded-full flex items-center justify-center mx-auto mb-4">
                <span className="text-2xl">🎨</span>
              </div>
              <h3 className="text-xl font-semibold text-white mb-2">No artwork yet</h3>
              <p className="text-text-muted mb-6">
                Start creating amazing AI art with our Telegram bot
              </p>
              <a
                href="https://t.me/your_bot_username"
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex px-6 py-3 bg-gradient-to-r from-primary to-accent text-white font-medium rounded-lg hover:opacity-90 transition-opacity"
              >
                Get Started
              </a>
            </div>
          ) : (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
              {artworks.map((artwork) => (
                <div
                  key={artwork.id}
                  className="bg-surface border border-border rounded-xl overflow-hidden hover:border-primary/50 transition-colors cursor-pointer"
                  onClick={() => setSelectedArtwork(artwork)}
                >
                  <div className="aspect-square relative">
                    <img
                      src={artwork.imageUrl}
                      alt={artwork.prompt}
                      className="w-full h-full object-cover"
                    />
                    <div className="absolute top-2 right-2">
                      <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                        artwork.type === 'generate' 
                          ? 'bg-blue-500/20 text-blue-400 border border-blue-500/30'
                          : 'bg-purple-500/20 text-purple-400 border border-purple-500/30'
                      }`}>
                        {artwork.type === 'generate' ? 'Generated' : 'Edited'}
                      </span>
                    </div>
                  </div>
                  <div className="p-4">
                    <p className="text-white font-medium truncate mb-2">
                      {artwork.prompt}
                    </p>
                    <p className="text-text-muted text-sm">
                      {new Date(artwork.createdAt).toLocaleDateString()}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </main>

      {/* Artwork Modal */}
      {selectedArtwork && (
        <div className="fixed inset-0 bg-black/80 flex items-center justify-center p-4 z-50">
          <div className="bg-surface border border-border rounded-xl max-w-2xl w-full max-h-[90vh] overflow-hidden">
            <div className="flex items-center justify-between p-4 border-b border-border">
              <h3 className="text-lg font-semibold text-white">Artwork Details</h3>
              <button
                onClick={() => setSelectedArtwork(null)}
                className="w-8 h-8 flex items-center justify-center rounded-lg hover:bg-surface-2 transition-colors"
              >
                <span className="text-text-muted text-xl">×</span>
              </button>
            </div>
            <div className="p-4">
              <img
                src={selectedArtwork.imageUrl}
                alt={selectedArtwork.prompt}
                className="w-full max-h-96 object-contain rounded-lg mb-4"
              />
              <div className="space-y-3">
                <div>
                  <label className="text-sm font-medium text-text-muted block mb-1">
                    Prompt
                  </label>
                  <p className="text-white">{selectedArtwork.prompt}</p>
                </div>
                <div className="flex items-center justify-between">
                  <div>
                    <label className="text-sm font-medium text-text-muted block mb-1">
                      Type
                    </label>
                    <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                      selectedArtwork.type === 'generate' 
                        ? 'bg-blue-500/20 text-blue-400 border border-blue-500/30'
                        : 'bg-purple-500/20 text-purple-400 border border-purple-500/30'
                    }`}>
                      {selectedArtwork.type === 'generate' ? 'Generated' : 'Edited'}
                    </span>
                  </div>
                  <div>
                    <label className="text-sm font-medium text-text-muted block mb-1">
                      Created
                    </label>
                    <p className="text-white text-sm">
                      {new Date(selectedArtwork.createdAt).toLocaleString()}
                    </p>
                  </div>
                </div>
              </div>
            </div>
            <div className="p-4 border-t border-border flex justify-end space-x-3">
              <a
                href={selectedArtwork.imageUrl}
                download
                className="px-4 py-2 bg-gradient-to-r from-primary to-accent text-white font-medium rounded-lg hover:opacity-90 transition-opacity"
              >
                Download
              </a>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default Dashboard