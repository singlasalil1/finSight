import { useState } from 'react';
import { Upload, CheckCircle, XCircle, Loader } from 'lucide-react';
import { uploadFile } from '../../services/api';

const FileUpload = ({ onUploadComplete }) => {
  const [selectedFile, setSelectedFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [uploadStatus, setUploadStatus] = useState(null);

  const handleFileSelect = (e) => {
    const file = e.target.files[0];
    if (file) {
      const fileType = file.name.split('.').pop().toLowerCase();
      if (fileType === 'pdf' || fileType === 'csv') {
        setSelectedFile(file);
        setUploadStatus(null);
      } else {
        setUploadStatus({ type: 'error', message: 'Only PDF and CSV files are supported' });
      }
    }
  };

  const handleUpload = async () => {
    if (!selectedFile) return;

    setUploading(true);
    setUploadStatus(null);

    try {
      const response = await uploadFile(selectedFile);
      setUploadStatus({
        type: 'success',
        message: `Successfully uploaded ${response.data.total_transactions} transactions from ${response.data.bank_name}`,
      });
      setSelectedFile(null);

      if (onUploadComplete) {
        onUploadComplete(response.data);
      }
    } catch (error) {
      setUploadStatus({
        type: 'error',
        message: error.response?.data?.detail || 'Error uploading file',
      });
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="card">
      <h3 className="text-xl font-semibold mb-4">Upload Bank Statement</h3>

      <div className="border-2 border-dashed border-gray-300 rounded-lg p-8 text-center">
        <Upload className="mx-auto mb-4 text-gray-400" size={48} />

        <input
          type="file"
          accept=".pdf,.csv"
          onChange={handleFileSelect}
          className="hidden"
          id="file-upload"
          disabled={uploading}
        />

        <label
          htmlFor="file-upload"
          className="btn-primary cursor-pointer inline-block"
        >
          Select File
        </label>

        <p className="text-sm text-gray-500 mt-2">
          Supported formats: PDF, CSV (Max 50MB)
        </p>
      </div>

      {selectedFile && (
        <div className="mt-4 flex items-center justify-between bg-gray-50 p-4 rounded-lg">
          <div>
            <p className="font-medium">{selectedFile.name}</p>
            <p className="text-sm text-gray-500">
              {(selectedFile.size / 1024 / 1024).toFixed(2)} MB
            </p>
          </div>
          <button
            onClick={handleUpload}
            disabled={uploading}
            className="btn-primary flex items-center space-x-2"
          >
            {uploading ? (
              <>
                <Loader className="animate-spin" size={16} />
                <span>Uploading...</span>
              </>
            ) : (
              <>
                <Upload size={16} />
                <span>Upload</span>
              </>
            )}
          </button>
        </div>
      )}

      {uploadStatus && (
        <div
          className={`mt-4 p-4 rounded-lg flex items-start space-x-3 ${
            uploadStatus.type === 'success'
              ? 'bg-green-50 text-green-800'
              : 'bg-red-50 text-red-800'
          }`}
        >
          {uploadStatus.type === 'success' ? (
            <CheckCircle size={20} className="flex-shrink-0 mt-0.5" />
          ) : (
            <XCircle size={20} className="flex-shrink-0 mt-0.5" />
          )}
          <p>{uploadStatus.message}</p>
        </div>
      )}
    </div>
  );
};

export default FileUpload;
