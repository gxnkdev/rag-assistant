import DocumentUploader from "@/components/DocumentUploader";
import ChatPanel from "@/components/ChatPanel";

export default function Home() {
  return (
    <div className="min-h-screen bg-zinc-50 dark:bg-black py-10 px-4 sm:px-8">
      <main className="mx-auto max-w-3xl flex flex-col gap-6">
        <header>
          <h1 className="text-2xl font-semibold text-black dark:text-zinc-50">
            RAG Assistant
          </h1>
          <p className="text-sm text-zinc-500">
            Upload documents and ask questions answered only from their content.
          </p>
        </header>
        <DocumentUploader />
        <ChatPanel />
      </main>
    </div>
  );
}
