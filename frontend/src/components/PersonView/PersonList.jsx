import { useState } from 'react';
import { formatCurrency } from '../../utils/formatters';
import { Search, User, ArrowUpDown, TrendingDown, TrendingUp } from 'lucide-react';
import PersonDetail from './PersonDetail';

const PersonList = ({ vendors, loading }) => {
  const [selectedVendor, setSelectedVendor] = useState(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [sortBy, setSortBy] = useState('transaction_count'); // transaction_count, total_debit, total_credit, vendor
  const [sortDirection, setSortDirection] = useState('desc');

  if (loading) {
    return (
      <div className="card">
        <div className="text-center py-12">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading vendors...</p>
        </div>
      </div>
    );
  }

  // Filter vendors
  const filteredVendors = vendors?.filter((vendor) =>
    vendor.vendor.toLowerCase().includes(searchTerm.toLowerCase())
  );

  // Sort vendors
  const sortedVendors = [...(filteredVendors || [])].sort((a, b) => {
    let aValue = a[sortBy];
    let bValue = b[sortBy];

    if (sortBy === 'vendor') {
      aValue = aValue.toLowerCase();
      bValue = bValue.toLowerCase();
    }

    if (aValue < bValue) return sortDirection === 'asc' ? -1 : 1;
    if (aValue > bValue) return sortDirection === 'asc' ? 1 : -1;
    return 0;
  });

  const handleSort = (field) => {
    if (sortBy === field) {
      setSortDirection(sortDirection === 'asc' ? 'desc' : 'asc');
    } else {
      setSortBy(field);
      setSortDirection('desc');
    }
  };

  return (
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <div className="card">
        <h3 className="text-xl font-semibold mb-4">
          Vendors ({vendors?.length || 0})
        </h3>

        {/* Search and Sort Controls */}
        <div className="space-y-3 mb-4">
          <div className="relative">
            <Search
              className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400"
              size={18}
            />
            <input
              type="text"
              placeholder="Search vendors..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="input-field pl-10 w-full"
            />
          </div>

          {/* Sort Buttons */}
          <div className="flex gap-2 flex-wrap">
            <button
              onClick={() => handleSort('transaction_count')}
              className={`px-3 py-1 rounded text-sm flex items-center gap-1 ${
                sortBy === 'transaction_count' ? 'bg-blue-100 text-blue-700' : 'bg-gray-100 text-gray-600'
              }`}
            >
              Transactions <ArrowUpDown size={14} />
            </button>
            <button
              onClick={() => handleSort('total_debit')}
              className={`px-3 py-1 rounded text-sm flex items-center gap-1 ${
                sortBy === 'total_debit' ? 'bg-red-100 text-red-700' : 'bg-gray-100 text-gray-600'
              }`}
            >
              Debit <TrendingDown size={14} />
            </button>
            <button
              onClick={() => handleSort('total_credit')}
              className={`px-3 py-1 rounded text-sm flex items-center gap-1 ${
                sortBy === 'total_credit' ? 'bg-green-100 text-green-700' : 'bg-gray-100 text-gray-600'
              }`}
            >
              Credit <TrendingUp size={14} />
            </button>
            <button
              onClick={() => handleSort('vendor')}
              className={`px-3 py-1 rounded text-sm flex items-center gap-1 ${
                sortBy === 'vendor' ? 'bg-blue-100 text-blue-700' : 'bg-gray-100 text-gray-600'
              }`}
            >
              Name <ArrowUpDown size={14} />
            </button>
          </div>
        </div>

        {/* Vendor List */}
        <div className="space-y-2 max-h-[600px] overflow-y-auto">
          {sortedVendors?.length === 0 ? (
            <p className="text-center text-gray-600 py-8">No vendors found</p>
          ) : (
            sortedVendors?.map((vendor) => (
              <div
                key={vendor.vendor}
                onClick={() => setSelectedVendor(vendor.vendor)}
                className={`p-4 rounded-lg border cursor-pointer transition-all ${
                  selectedVendor === vendor.vendor
                    ? 'border-blue-500 bg-blue-50'
                    : 'border-gray-200 hover:border-blue-300 hover:bg-gray-50'
                }`}
              >
                <div className="flex items-start justify-between">
                  <div className="flex items-center space-x-3">
                    <div className="bg-blue-100 p-2 rounded-full">
                      <User size={18} className="text-blue-600" />
                    </div>
                    <div>
                      <p className="font-medium text-gray-900">{vendor.vendor}</p>
                      <p className="text-xs text-gray-500">
                        {vendor.transaction_count} transactions
                      </p>
                    </div>
                  </div>
                  <div className="text-right">
                    <p className="text-sm font-semibold text-gray-900">
                      {formatCurrency(vendor.total_amount)}
                    </p>
                    <p className="text-xs text-gray-500">total</p>
                  </div>
                </div>

                <div className="mt-3 grid grid-cols-2 gap-2 text-sm">
                  <div className="bg-red-50 p-2 rounded">
                    <p className="text-xs text-gray-600">Debit (Paid)</p>
                    <p className="font-medium text-red-600">
                      {formatCurrency(vendor.total_debit)}
                    </p>
                  </div>
                  <div className="bg-green-50 p-2 rounded">
                    <p className="text-xs text-gray-600">Credit (Received)</p>
                    <p className="font-medium text-green-600">
                      {formatCurrency(vendor.total_credit)}
                    </p>
                  </div>
                </div>
              </div>
            ))
          )}
        </div>
      </div>

      {/* Vendor Detail */}
      <div>
        {selectedVendor ? (
          <PersonDetail personName={selectedVendor} />
        ) : (
          <div className="card">
            <div className="text-center py-12 text-gray-500">
              <User size={48} className="mx-auto mb-4 opacity-50" />
              <p>Select a vendor to view transaction details</p>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default PersonList;
