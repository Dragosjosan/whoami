interface ErrorCardProps {
  title: string;
  message: string;
}

export function ErrorCard({ title, message }: ErrorCardProps) {
  return (
    <section className="card reject-card" role="status">
      <div className="reject-head">
        <span className="reject-dot" />
        <span>{title}</span>
      </div>
      <p className="reject-msg">{message}</p>
    </section>
  );
}
