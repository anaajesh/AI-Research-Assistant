import { useState } from "react";

function App() {

  //constant variables + useState hooks
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [uploadMessage, setUploadMessage] = useState("");

  async function handleSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();

    if (!question.trim()) return;

    setLoading(true);
    setError("");
    setAnswer("");

    try {
      const response = await fetch("http://127.0.0.1:8000/ask", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ question: question }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Something went wrong.");
      }

      setAnswer(data.answer);

    } catch (err) {
      setError(
        err instanceof Error ? err.message : "An unexpected error occurred."
      );
    } finally {
      setLoading(false);
    }
  }

  async function handleUpload() {
    if (!selectedFile) {
      setUploadMessage("Please select a PDF first.");
      return;
    }

    setUploadMessage("Uploading...");

    const formData = new FormData();
    formData.append("file", selectedFile);

    try {
      const response = await fetch("http://127.0.0.1:8000/upload", {
        method: "POST",
        body: formData,
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Upload failed.");
      }

      setUploadMessage(
        `Successfully uploaded ${data.filename}! Extracted ${data.page_count} pages.`
      );

    } catch (err) {
      setUploadMessage(
        err instanceof Error ? err.message : "Something went wrong while uploading the PDF."
      );
      console.error(err);
    }
  }

  return (
    <div>
      <h1>AI Research Assistant</h1>

      <div>
        <h2>Upload a Document</h2>

        <input
          type="file"
          accept=".pdf,application/pdf"
          onChange={(e) => {
            setSelectedFile(e.target.files?.[0] || null);
          }}
        />

        <button type="button" onClick={handleUpload}>
          Upload PDF
        </button>

        {uploadMessage && <p>{uploadMessage}</p>}
      </div>

      <form onSubmit={handleSubmit}>
        <input
          type="text"
          placeholder="Ask a question..."
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
        />

        <button type="submit" disabled={loading}>
          {loading ? "Thinking..." : "Submit"}
        </button>
      </form>

      {error && <p>Error: {error}</p>}

      {answer && (
        <div>
          <h2>AI Response</h2>
          <textarea
            value={answer}
            readOnly
            rows={8}
          />
        </div>
      )}
    </div>
  );
}

export default App;
