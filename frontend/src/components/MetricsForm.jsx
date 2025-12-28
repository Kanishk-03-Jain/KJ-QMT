import React, { useState, useRef } from "react";
import axios from "axios";

export default function MetricsForm() {
  const [projectDir, setProjectDir] = useState("");
  const [ignoreDirs, setIgnoreDirs] = useState("node_modules,build,.next");
  const [outputDir, setOutputDir] = useState("reports");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
    const [selectedFiles, setSelectedFiles] = useState([]);
    const dirInputRef = useRef(null);
    const fileInputRef = useRef(null);
        const [checkedFiles, setCheckedFiles] = useState(new Set());

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);

    try {
      if (selectedFiles && selectedFiles.length > 0) {
      } else {
        if (!projectDir || projectDir.trim() === "") {
          setError("Project directory cannot be empty. Please enter a path or select files.");
          setLoading(false);
          return;
        }
      }
      
      if (!outputDir || outputDir.trim() === "") {
        setError("Output directory cannot be empty.");
        setLoading(false);
        return;
      }

      const formData = new FormData();
            if (selectedFiles && selectedFiles.length > 0) {
                formData.append("uploaded", "true");
                selectedFiles.forEach((f) => formData.append("project_files", f));
            } else {
                formData.append("project_dir", projectDir);
            }
      formData.append("ignore_dirs", ignoreDirs);
      formData.append("output_dir", outputDir);

  const apiBase = import.meta.env.VITE_API_BASE || "http://127.0.0.1:8000";
  const res = await axios.post(`${apiBase}/api/analyze/`, formData);
      setResult(res.data);
    } catch (err) {
      if (err.response && err.response.data && err.response.data.detail) {
        setError(`Error: ${err.response.data.detail}`);
      } else if (err.message) {
        setError(`Error: ${err.message}`);
      } else {
        setError("Error analyzing project. Check backend logs.");
      }
    } finally {
      setLoading(false);
    }
  };

    const handleDirPick = () => {
        if (dirInputRef.current) dirInputRef.current.click();
    };

    const handleFilePick = () => {
        if (fileInputRef.current) fileInputRef.current.click();
    };

    const onFilesSelected = (e) => {
        const files = Array.from(e.target.files || []);
        setSelectedFiles(files);
        if (files.length > 0) setProjectDir("");
        setCheckedFiles(new Set());
    };

    const clearSelection = () => {
        setSelectedFiles([]);
        setCheckedFiles(new Set());
    };

    const selectedFileNames = selectedFiles.map((f) => f.webkitRelativePath || f.name);
    const selectedFolder = selectedFileNames.length > 0 && selectedFileNames[0].includes("/")
        ? selectedFileNames[0].split("/")[0]
        : null;

    const idOf = (file) => (file.webkitRelativePath ? file.webkitRelativePath : file.name);

    const toggleCheck = (id) => {
        setCheckedFiles((prev) => {
            const next = new Set(prev);
            if (next.has(id)) next.delete(id);
            else next.add(id);
            return next;
        });
    };

    const selectAll = () => {
        const all = new Set(selectedFileNames.map((n) => n));
        setCheckedFiles(all);
    };

    const deselectAll = () => {
        setCheckedFiles(new Set());
    };

    const removeSelected = () => {
        if (checkedFiles.size === 0) return;
        setSelectedFiles((prev) => prev.filter((f) => !checkedFiles.has(idOf(f))));
        setCheckedFiles(new Set());
    };

    const removeFolder = () => {
        if (!selectedFolder) return;
        const prefix = selectedFolder + "/";
        setSelectedFiles((prev) => prev.filter((f) => {
            const id = idOf(f);
            return !id.startsWith(prefix);
        }));
        setCheckedFiles(new Set());
    };

const getReportPath = () => {
    if (!projectDir) return outputDir || "";
    return `${outputDir}`;
};

return (
    <div className="bg-white border border-gray-200 rounded-lg p-8 w-full max-w-2xl">
        <h2 className="text-2xl font-medium mb-8 text-gray-900 text-center">
            Code Metrics Analyzer
        </h2>

        <form onSubmit={handleSubmit} className="space-y-5">
            <div>
                <label className="block text-gray-700 font-medium mb-2 text-sm">
                    Project Directory
                </label>
                <input
                    type="text"
                    value={projectDir}
                    onChange={(e) => setProjectDir(e.target.value)}
                    placeholder="Complete path to your project"
                    className="w-full p-2.5 border border-gray-300 rounded focus:outline-none focus:ring-1 focus:ring-gray-400 focus:border-gray-400 text-sm"
                />
            </div>

            <div className="flex items-center gap-3">
                <button
                    type="button"
                    onClick={handleDirPick}
                    className="bg-gray-900 hover:bg-gray-800 text-white py-2 px-4 rounded text-sm font-medium transition-colors"
                >
                    Choose Folder
                </button>

                <div className="text-sm text-gray-600 flex-1">
                    {selectedFiles.length > 0 ? (
                        <div>
                            {selectedFolder && (
                                <div className="mb-1 font-medium">Selected folder: {selectedFolder}</div>
                            )}
                            <div className="flex items-center gap-2 mb-2">
                                <button type="button" onClick={selectAll} className="text-xs bg-gray-100 hover:bg-gray-200 text-gray-700 py-1 px-2 rounded transition-colors">Select all</button>
                                <button type="button" onClick={deselectAll} className="text-xs bg-gray-100 hover:bg-gray-200 text-gray-700 py-1 px-2 rounded">Deselect</button>
                                <button type="button" onClick={removeSelected} className="text-xs bg-gray-100 hover:bg-gray-200 text-gray-700 py-1 px-2 rounded">Remove selected</button>
                                <button type="button" onClick={removeFolder} disabled={!selectedFolder} className="text-xs bg-gray-100 hover:bg-gray-200 text-gray-700 py-1 px-2 rounded disabled:opacity-50">Remove folder</button>
                            </div>
                            <div className="max-h-40 overflow-auto bg-gray-50 border border-gray-200 flex-wrap p-2 rounded text-xs">
                                <ul className="text-sm list-inside">
                                    {selectedFiles.map((file, i) => {
                                        const id = idOf(file);
                                        const checked = checkedFiles.has(id);
                                        const name = selectedFileNames[i];
                                        return (
                                            <li key={id} className="flex items-start gap-2 wrap-break-word">
                                                <input className="mt-1 shrink-0" type="checkbox" checked={checked} onChange={() => toggleCheck(id)} />
                                                <span className="whitespace-normal wrap-break-word">{name}</span>
                                            </li>
                                        );
                                    })}
                                </ul>
                            </div>
                        </div>
                    ) : (
                        "No files selected"
                    )}
                </div>

                <input
                    ref={dirInputRef}
                    type="file"
                    webkitdirectory="true"
                    directory="true"
                    multiple
                    onChange={onFilesSelected}
                    style={{ display: "none" }}
                />

                <input
                    ref={fileInputRef}
                    type="file"
                    multiple
                    onChange={onFilesSelected}
                    style={{ display: "none" }}
                />
                <button
                    type="button"
                    onClick={clearSelection}
                    className="ml-3 bg-gray-100 hover:bg-gray-200 text-gray-700 py-2 px-3 rounded text-sm font-medium transition-colors"
                >
                    Clear Selection
                </button>
            </div>

            <div>
                <label className="block text-gray-700 font-medium mb-2 text-sm">
                    Ignore Folders
                </label>
                <input
                    type="text"
                    value={ignoreDirs}
                    onChange={(e) => setIgnoreDirs(e.target.value)}
                    className="w-full p-2.5 border border-gray-300 rounded focus:outline-none focus:ring-1 focus:ring-gray-400 focus:border-gray-400 text-sm"
                />
            </div>

            <div>
                <label className="block text-gray-700 font-medium mb-2 text-sm">
                    Output Directory
                </label>
                <input
                    type="text"
                    value={outputDir}
                    onChange={(e) => setOutputDir(e.target.value)}
                    className="w-full p-2.5 border border-gray-300 rounded focus:outline-none focus:ring-1 focus:ring-gray-400 focus:border-gray-400 text-sm"
                />
            </div>

            <button
                type="submit"
                disabled={loading}
                className="w-full bg-gray-900 hover:bg-gray-800 text-white font-medium py-2.5 px-4 rounded transition-colors disabled:opacity-50 disabled:cursor-not-allowed text-sm"
            >
                {loading ? "Analyzing..." : "Run Analysis"}
            </button>
        </form>

        {error && (
            <p className="mt-6 text-red-600 font-medium text-center text-sm">{error}</p>
        )}

        {result && (
            <div className="mt-8 bg-gray-50 p-5 rounded border border-gray-200 text-left">
                <h3 className="text-base font-medium mb-3 text-gray-900">
                    Analysis Complete
                </h3>

                <p className="font-medium mb-2 text-sm text-gray-700">Reports saved to:</p>
                <pre className="bg-white border border-gray-200 rounded p-2 text-xs overflow-auto text-gray-600">
                    {getReportPath()}
                </pre>
            </div>
        )}
    </div>
);
}