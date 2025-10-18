import { useState, useEffect } from 'react';
import { getUploads, deleteUpload } from '../services/api';
import Header from '../components/Layout/Header';
import FileUpload from '../components/Upload/FileUpload';
import { formatDate } from '../utils/formatters';
import { Trash2, CheckCircle, XCircle, Clock } from 'lucide-react';

const Upload = () => {
  const [uploads, setUploads] = useState([]);

  useEffect(() => {
    loadUploads();
  }, []);

  const loadUploads = async () => {
    try {
      const response = await getUploads();
      setUploads(response.data);
    } catch (error) {
      console.error('Error loading uploads:', error);
    }
  };

  const handleDelete = async (uploadId) => {
    if (window.confirm('Are you sure you want to delete this upload?')) {
      try {
        await deleteUpload(uploadId);
        loadUploads();
      } catch (error) {
        console.error('Error deleting upload:', error);
      }
    }
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'completed':
        return <CheckCircle className="text-green-500" size={18} />;
      case 'failed':
        return <XCircle className="text-red-500" size={18} />;
      default:
        return <Clock className="text-yellow-500" size={18} />;
    }
  };

  return (
    <div className="flex-1 overflow-auto">
      <Header
        title="Upload Files"
        subtitle="Upload bank statements in PDF or CSV format"
      />

      <div className="p-8 space-y-6">
        <FileUpload onUploadComplete={loadUploads} />

        {/* Upload History */}
        <div className="card">
          <h3 className="text-xl font-semibold mb-4">Upload History</h3>

          {uploads.length === 0 ? (
            <p className="text-center text-gray-600 py-8">
              No uploads yet. Upload your first bank statement above.
            </p>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead>
                  <tr className="border-b">
                    <th className="text-left py-3 px-4 font-medium text-gray-700">
                      Status
                    </th>
                    <th className="text-left py-3 px-4 font-medium text-gray-700">
                      Filename
                    </th>
                    <th className="text-left py-3 px-4 font-medium text-gray-700">
                      Bank
                    </th>
                    <th className="text-left py-3 px-4 font-medium text-gray-700">
                      Transactions
                    </th>
                    <th className="text-left py-3 px-4 font-medium text-gray-700">
                      Upload Date
                    </th>
                    <th className="text-left py-3 px-4 font-medium text-gray-700">
                      Actions
                    </th>
                  </tr>
                </thead>
                <tbody>
                  {uploads.map((upload) => (
                    <tr key={upload.id} className="border-b hover:bg-gray-50">
                      <td className="py-3 px-4">
                        <div className="flex items-center space-x-2">
                          {getStatusIcon(upload.status)}
                          <span className="text-sm capitalize">{upload.status}</span>
                        </div>
                      </td>
                      <td className="py-3 px-4">
                        <span className="text-sm">{upload.filename}</span>
                      </td>
                      <td className="py-3 px-4">
                        <span className="text-sm font-medium">{upload.bank_name}</span>
                      </td>
                      <td className="py-3 px-4">
                        <span className="text-sm">{upload.total_transactions}</span>
                      </td>
                      <td className="py-3 px-4">
                        <span className="text-sm text-gray-600">
                          {formatDate(upload.upload_date)}
                        </span>
                      </td>
                      <td className="py-3 px-4">
                        <button
                          onClick={() => handleDelete(upload.id)}
                          className="text-red-600 hover:text-red-800"
                          title="Delete upload"
                        >
                          <Trash2 size={18} />
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default Upload;
