import React from "react";
import { useNavigate } from "react-router-dom";

const Home = () => {
  const navigate = useNavigate();

  const cards = [
    {
      title: "Metrics Analysis",
      desc: "Analyze Halstead, Information Flow, and Live Variable metrics for your codebase.",
      icon: "📊",
      path: "/metrics",
    },
    {
      title: "Testing",
      desc: "Run and visualize your project's unit and integration test reports.",
      icon: "🧪",
      path: "/commingsoon",
    },
    {
      title: "Quality Insights",
      desc: "Get deep insights into maintainability and overall code quality health.",
      icon: "⚙️",
      path: "/commingsoon",
    },
  ];

  return (
    <div className="min-h-screen flex flex-col bg-white">
      <nav className="w-full border-b border-gray-200 py-4 px-6 flex items-center justify-between">
        <div className="flex items-center">
          <img src="/Logo.png" alt="KJ-QMT" className="h-15 w-auto" />
        </div>
      </nav>

      <div className="flex-1 flex flex-col justify-center items-center px-4">
        <h1 className="text-3xl font-medium mb-3 text-gray-900">Hi there!</h1>
      <p className="text-sm mb-10 text-gray-600">
        What would you like to do today?
      </p>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 w-full max-w-5xl">
        {cards.map((card, index) => (
          <div
            key={index}
            onClick={() => navigate(card.path)}
            className="cursor-pointer bg-white border border-gray-200 rounded-lg p-6 hover:border-gray-300 hover:shadow-sm transition-all"
          >
            <div className="text-4xl mb-3">{card.icon}</div>
            <h2 className="text-lg font-medium mb-2 text-gray-900">{card.title}</h2>
            <p className="text-sm text-gray-600">{card.desc}</p>
          </div>
        ))}
      </div>
    </div>
    </div>
  );
};

export default Home;