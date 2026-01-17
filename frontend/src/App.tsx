import { useEffect, useState } from 'react';
import { Button } from '@headlessui/react';

export default function App() {
  const [isDark, setIsDark] = useState(() => {
    if (typeof window !== 'undefined') {
      return localStorage.getItem('theme') === 'dark' ||
        (!localStorage.getItem('theme') &&
          window.matchMedia('(prefers-color-scheme: dark)').matches);
    }
    return false;
  });

  useEffect(() => {
    const root = document.documentElement;
    if (isDark) {
      root.classList.add('dark');
      localStorage.setItem('theme', 'dark');
    } else {
      root.classList.remove('dark');
      localStorage.setItem('theme', 'light');
    }
  }, [isDark]);

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 dark:from-slate-900 dark:to-slate-800 flex items-center justify-center transition-colors duration-300">
      <div className="absolute top-6 right-6">
        <Button
          onClick={() => setIsDark(!isDark)}
          className="px-4 py-2 rounded-lg font-semibold bg-slate-200 dark:bg-slate-700 text-gray-900 dark:text-gray-100 hover:bg-slate-300 dark:hover:bg-slate-600 transition-colors"
        >
          {isDark ? '☀️ Light' : '🌙 Dark'}
        </Button>
      </div>
      <div className="text-center">
        <h1 className="text-4xl font-bold text-gray-900 dark:text-white mb-4">
          Welcome to lecturequery
        </h1>
        <p className="text-lg text-gray-600 dark:text-gray-300 mb-8">
          Built with React, TypeScript, and Tailwind CSS
        </p>
        <Button className="px-6 py-3 bg-indigo-600 dark:bg-indigo-500 text-white font-semibold rounded-lg hover:bg-indigo-700 dark:hover:bg-indigo-600 transition-colors">
          Get Started
        </Button>
      </div>
    </div>
  );
}
