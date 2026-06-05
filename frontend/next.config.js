/** @type {import('next').NextConfig} */
const nextConfig = {
  output: 'standalone',
  // When NEXT_PUBLIC_API_URL is empty or unset, requests go through Next.js rewrites
  // This allows Docker deployments where the browser can only reach the frontend
  async rewrites() {
    const backendUrl = process.env.BACKEND_URL || 'http://localhost:8000'
    return [
      {
        source: '/api/:path*',
        destination: `${backendUrl}/api/:path*`,
      },
    ]
  },
}

module.exports = nextConfig
