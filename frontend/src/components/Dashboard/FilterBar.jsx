import { useState, useEffect } from 'react';
import { Search } from 'lucide-react';

const FilterBar = ({ filters, onFilterChange, availableYears = [] }) => {
  const [vendors, setVendors] = useState([]);
  const [vendorSummary, setVendorSummary] = useState([]);
  const currentYear = new Date().getFullYear();
  const years = availableYears.length > 0 ? availableYears : [currentYear];

  const months = [
    { value: '', label: 'All Months' },
    { value: 1, label: 'January' },
    { value: 2, label: 'February' },
    { value: 3, label: 'March' },
    { value: 4, label: 'April' },
    { value: 5, label: 'May' },
    { value: 6, label: 'June' },
    { value: 7, label: 'July' },
    { value: 8, label: 'August' },
    { value: 9, label: 'September' },
    { value: 10, label: 'October' },
    { value: 11, label: 'November' },
    { value: 12, label: 'December' },
  ];

  const transactionTypes = [
    { value: '', label: 'All Types' },
    { value: 'credit', label: 'Credit' },
    { value: 'debit', label: 'Debit' },
  ];

  // Fetch vendors on mount
  useEffect(() => {
    fetchVendors();
    fetchVendorSummary();
  }, []);

  const fetchVendors = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/transactions/vendors/list');
      const data = await response.json();
      setVendors(data);
    } catch (error) {
      console.error('Error fetching vendors:', error);
    }
  };

  const fetchVendorSummary = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/transactions/vendors/summary');
      const data = await response.json();
      setVendorSummary(data);
    } catch (error) {
      console.error('Error fetching vendor summary:', error);
    }
  };

  // Get vendor stats for selected vendor
  const selectedVendorStats = filters.person_name
    ? vendorSummary.find(v => v.vendor === filters.person_name)
    : null;

  return (
    <div className="card">
      <div className="grid grid-cols-1 md:grid-cols-5 gap-4">
        {/* Search */}
        <div className="relative">
          <Search
            className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400"
            size={18}
          />
          <input
            type="text"
            placeholder="Search transactions..."
            value={filters.search || ''}
            onChange={(e) => onFilterChange({ ...filters, search: e.target.value })}
            className="input-field pl-10 w-full"
          />
        </div>

        {/* Year Filter */}
        <select
          value={filters.year || ''}
          onChange={(e) =>
            onFilterChange({ ...filters, year: e.target.value ? parseInt(e.target.value) : null })
          }
          className="input-field"
        >
          <option value="">All Years</option>
          {years.map((year) => (
            <option key={year} value={year}>
              {year}
            </option>
          ))}
        </select>

        {/* Month Filter */}
        <select
          value={filters.month || ''}
          onChange={(e) =>
            onFilterChange({
              ...filters,
              month: e.target.value ? parseInt(e.target.value) : null,
            })
          }
          className="input-field"
        >
          {months.map((month) => (
            <option key={month.label} value={month.value}>
              {month.label}
            </option>
          ))}
        </select>

        {/* Type Filter */}
        <select
          value={filters.type || ''}
          onChange={(e) => onFilterChange({ ...filters, type: e.target.value || null })}
          className="input-field"
        >
          {transactionTypes.map((type) => (
            <option key={type.label} value={type.value}>
              {type.label}
            </option>
          ))}
        </select>

        {/* Vendor Filter */}
        <select
          value={filters.person_name || ''}
          onChange={(e) => onFilterChange({ ...filters, person_name: e.target.value || null })}
          className="input-field"
        >
          <option value="">All Vendors</option>
          {vendors.map((vendor) => (
            <option key={vendor.name} value={vendor.name}>
              {vendor.name}
            </option>
          ))}
        </select>
      </div>

      {/* Vendor Summary - Show when vendor is selected */}
      {selectedVendorStats && (
        <div className="mt-4 p-4 bg-blue-50 rounded-lg border border-blue-200">
          <h4 className="font-semibold text-blue-900 mb-3">
            Vendor Summary: {filters.person_name}
          </h4>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div>
              <p className="text-xs text-blue-600 mb-1">Total Transactions</p>
              <p className="text-lg font-bold text-blue-900">
                {selectedVendorStats.transaction_count}
              </p>
            </div>
            <div>
              <p className="text-xs text-red-600 mb-1">Total Debit</p>
              <p className="text-lg font-bold text-red-600">
                ₹{selectedVendorStats.total_debit.toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
              </p>
            </div>
            <div>
              <p className="text-xs text-green-600 mb-1">Total Credit</p>
              <p className="text-lg font-bold text-green-600">
                ₹{selectedVendorStats.total_credit.toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
              </p>
            </div>
            <div>
              <p className="text-xs text-gray-600 mb-1">Net Amount</p>
              <p className="text-lg font-bold text-gray-900">
                ₹{selectedVendorStats.total_amount.toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
              </p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default FilterBar;
