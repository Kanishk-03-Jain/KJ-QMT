import React from "react";
import MetricsForm from "../components/MetricsForm";

const Metrics = () => {
  return (
    <div className="min-h-screen bg-white">
      <header className="text-center py-12">
        <h1 className="text-3xl font-semibold text-gray-900">
          KJ-QMT
        </h1>
        <p className="text-gray-600 mt-3 text-sm">
          Run code quality and complexity analysis on your project.
        </p>
      </header>

      <div className="flex justify-center px-4">
        <MetricsForm />
      </div>
    </div>
  );
};

export default Metrics;