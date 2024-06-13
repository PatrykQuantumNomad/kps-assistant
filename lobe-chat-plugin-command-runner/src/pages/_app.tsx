/**
 * @file _app.tsx
 * @description Custom App component for initializing pages in a Next.js application, including theme management and global styles.
 * @version 1.0.0
 * @date 2024-06-13
 * @copyright 2024 Translucent Computing Inc
 */

import { ThemeProvider } from '@lobehub/ui';
import type { AppProps } from 'next/app';

import './global.css';

// The App component is the root component for the Next.js application.
// It wraps all page components with the ThemeProvider to manage theme settings globally.
export default function App({ Component, pageProps }: AppProps) {
  return (
    // ThemeProvider provides theme context to the entire application.
    // `themeMode={'auto'}` configures the theme to automatically switch between light and dark modes.
    <ThemeProvider themeMode={'auto'}>
      {/* Render the active page component with its props */}
      <Component {...pageProps} />
    </ThemeProvider>
  );
}
