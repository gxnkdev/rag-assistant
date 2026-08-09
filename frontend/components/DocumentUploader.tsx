"use client";

import { useEffect, useState } from "react";
import { listDocuments, uploadDocument, type DocumentInfo } from "@/lib/api";

export default function DocumentUploader() {
  const [documents, setDocuments] = useState<DocumentInfo[]>([]);
  const [uploading, setUploading] = useState(false);

  useEffect(() => {
    listDocuments().then(setDocuments).catch(() => {});
  }, []);

  async function handleFileChange(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (!file) return;

    setUploading(true);
    try {
      const doc = await uploadDocument(file);
      setDocuments((prev) => [...prev, doc]);
    } catch {
      // ignore for portfolio scope
    } finally {
      setUploading(false);
      e.target.value = "";
    }
  }

  return (
    <div className="rounded-lg border border-gray-200 dark:border-gray-800 p-4">
      <h2 className="font-medium mb-2">Documents</h2>
      <label className="inline-block cursor-pointer text-sm rounded-lg border border-gray-300 dark:border-gray-700 px-3 py-1.5 mb-3">
        {uploading ? "Uploading…" : "Upload .txt or .pdf"}
        <input
          type="file"
          accept=".txt,.pdf"
          className="hidden"
          onChange={handleFileChange}
          disabled={uploading}
        />
      </label>
      <ul className="text-sm text-gray-500 flex flex-col gap-1">
        {documents.map((doc) => (
          <li key={doc.id}>
            {doc.name} <span className="text-gray-400">({doc.chunks} chunks)</span>
          </li>
        ))}
        {documents.length === 0 && <li>No documents uploaded yet.</li>}
      </ul>
    </div>
  );
}
