
import { useState } from "react";

function App() {
  const [question, setQuestion] = useState("");
  const [submittedQuestion, setSubmittedQuestion] = useState("");

  function handleSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();

    if (!question.trim()) return;

    setSubmittedQuestion(question);
    setQuestion("");
  }

  return (
    <div>
      <h1>AI Research Assistant</h1>

      <form onSubmit={handleSubmit}>
        <input
          type="text"
          placeholder="Ask a question..."
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
        />

        <button type="submit">Submit</button>
      </form>
      <p>ts our submitted question: {submittedQuestion}</p>
    </div>
  );
}

export default App;
