interface ErrorBannerProps {
  message: string | null;
}

export function ErrorBanner({ message }: ErrorBannerProps) {
  if (!message) return null;
  return (
    <div className="rounded-lg border border-danger/50 bg-danger/10 px-4 py-2 text-sm text-danger">
      {message}
    </div>
  );
}
