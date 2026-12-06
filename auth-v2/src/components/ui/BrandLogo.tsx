import React from 'react';
import {THEME_TOKENS} from '../../theme/tokens';

interface BrandLogoProps {
  size?: 'sm' | 'md' | 'lg';
  showWordmark?: boolean;
  className?: string;
}

export const BrandLogo: React.FC<BrandLogoProps> = ({
  size = 'md',
  showWordmark = true,
  className = '',
}) => {
  const iconDims =
    size === 'sm'
      ? 'w-9 h-9 rounded-xl border border-[#D4AF37]/40'
      : size === 'lg'
        ? 'w-16 h-16 rounded-2xl border-2 border-[#D4AF37]/70 ring-1 ring-inset ring-[#D4AF37]/25'
        : 'w-13 h-13 rounded-2xl border border-[#D4AF37]/60';

  return (
    <div className={`inline-flex items-center gap-3 select-none ${className}`}>
      <div
        className={`${iconDims} relative shrink-0 bg-[#121216] flex items-center justify-center shadow-[0_10px_28px_rgba(0,0,0,0.55)]`}
        aria-hidden="true"
      >
        <svg
          viewBox="0 0 48 48"
          fill="none"
          xmlns="http://www.w3.org/2000/svg"
          className="w-[70%] h-[70%]"
        >
          <defs>
            <linearGradient id="fsgGoldGrad" x1="8" y1="6" x2="40" y2="42" gradientUnits="userSpaceOnUse">
              <stop offset="0%" stopColor="#F3DC8D" />
              <stop offset="50%" stopColor="#D4AF37" />
              <stop offset="100%" stopColor="#9A7B22" />
            </linearGradient>
          </defs>
          {/* Three fortress spires ("سه قلعه") */}
          <path
            d="M11 33V19L14.5 16L18 19V33H11Z"
            stroke="url(#fsgGoldGrad)"
            strokeWidth="2.2"
            strokeLinejoin="round"
          />
          <path
            d="M20 33V12L24 8.5L28 12V33H20Z"
            fill="url(#fsgGoldGrad)"
            fillOpacity="0.16"
            stroke="url(#fsgGoldGrad)"
            strokeWidth="2.4"
            strokeLinejoin="round"
          />
          <path
            d="M30 33V19L33.5 16L37 19V33H30Z"
            stroke="url(#fsgGoldGrad)"
            strokeWidth="2.2"
            strokeLinejoin="round"
          />
          {/* Base barbell foundation line */}
          <path
            d="M7 36.5H41"
            stroke="url(#fsgGoldGrad)"
            strokeWidth="2.6"
            strokeLinecap="round"
          />
          <path
            d="M10 34V39M38 34V39"
            stroke="url(#fsgGoldGrad)"
            strokeWidth="2.4"
            strokeLinecap="round"
          />
        </svg>
      </div>

      {showWordmark && (
        <div className="flex flex-col text-right">
          <span
            className={`font-bold tracking-tight text-[#F4F4F5] whitespace-nowrap ${
              size === 'sm' ? 'text-sm' : size === 'lg' ? 'text-xl sm:text-2xl' : 'text-base sm:text-lg'
            }`}
          >
            {THEME_TOKENS.brand.nameFa}
          </span>
          {size !== 'sm' && (
            <span className="text-[11px] sm:text-xs font-medium text-[#D4AF37]/85 tracking-wide whitespace-nowrap">
              {THEME_TOKENS.brand.nameEn}
            </span>
          )}
        </div>
      )}
    </div>
  );
};
