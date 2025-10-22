import { useState } from 'react';
import { formatCurrency, formatDate } from '../../utils/formatters';
import { ArrowUpCircle, ArrowDownCircle, ArrowUpDown, Phone, ChevronLeft, ChevronRight } from 'lucide-react';

const TransactionList = ({ transactions, loading }) => {
  const [sortField, setSortField] = useState('date');
  const [sortDirection, setSortDirection] = useState('desc');
  const [currentPage, setCurrentPage] = useState(1);
  const itemsPerPage = 50;

  if (loading) {
    return (
      <div className="card">
        <div className="text-center py-12">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading transactions...</p>
        </div>
      </div>
    );
  }

  if (!transactions || transactions.length === 0) {
    return (
      <div className="card">
        <div className="text-center py-12">
          <p className="text-gray-600">No transactions found</p>
          <p className="text-sm text-gray-500 mt-2">
            Try adjusting your filters or upload a bank statement
          </p>
        </div>
      </div>
    );
  }

  // Sort transactions
  const sortedTransactions = [...transactions].sort((a, b) => {
    let aValue = a[sortField];
    let bValue = b[sortField];

    // Handle null/undefined values
    if (aValue == null) return 1;
    if (bValue == null) return -1;

    // Handle different types
    if (sortField === 'date') {
      aValue = new Date(aValue);
      bValue = new Date(bValue);
    } else if (sortField === 'amount' || sortField === 'balance') {
      aValue = parseFloat(aValue);
      bValue = parseFloat(bValue);
    } else {
      aValue = String(aValue).toLowerCase();
      bValue = String(bValue).toLowerCase();
    }

    if (aValue < bValue) return sortDirection === 'asc' ? -1 : 1;
    if (aValue > bValue) return sortDirection === 'asc' ? 1 : -1;
    return 0;
  });

  const handleSort = (field) => {
    if (sortField === field) {
      setSortDirection(sortDirection === 'asc' ? 'desc' : 'asc');
    } else {
      setSortField(field);
      setSortDirection('desc');
    }
    setCurrentPage(1); // Reset to first page when sorting
  };

  // Calculate pagination
  const totalPages = Math.ceil(sortedTransactions.length / itemsPerPage);
  const startIndex = (currentPage - 1) * itemsPerPage;
  const endIndex = startIndex + itemsPerPage;
  const paginatedTransactions = sortedTransactions.slice(startIndex, endIndex);

  const handlePageChange = (newPage) => {
    setCurrentPage(newPage);
    // Scroll to top of table
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const SortableHeader = ({ field, children, align = 'left' }) => (
    <th
      className={`py-3 px-4 font-medium text-gray-700 cursor-pointer hover:bg-gray-100 transition-colors ${
        align === 'right' ? 'text-right' : 'text-left'
      }`}
      onClick={() => handleSort(field)}
    >
      <div className={`flex items-center gap-2 ${align === 'right' ? 'justify-end' : ''}`}>
        {children}
        <ArrowUpDown
          size={14}
          className={`${sortField === field ? 'text-blue-600' : 'text-gray-400'}`}
        />
      </div>
    </th>
  );

  return (
    <div className="card">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-xl font-semibold">
          Transactions ({sortedTransactions.length})
        </h3>
        {totalPages > 1 && (
          <div className="text-sm text-gray-600">
            Showing {startIndex + 1}-{Math.min(endIndex, sortedTransactions.length)} of {sortedTransactions.length}
          </div>
        )}
      </div>

      <div className="overflow-auto max-h-[600px] relative">
        <table className="w-full table-fixed">
          <thead className="sticky top-0 bg-white z-10 shadow-sm">
            <tr className="border-b border-gray-200">
              <SortableHeader field="date">
                <span className="w-24">Date</span>
              </SortableHeader>
              <SortableHeader field="description">
                <span className="flex-1">Description</span>
              </SortableHeader>
              <SortableHeader field="person_name">
                <span className="w-32">Vendor</span>
              </SortableHeader>
              <SortableHeader field="phone_number">
                <span className="w-28">Phone</span>
              </SortableHeader>
              <SortableHeader field="amount" align="right">
                <span className="w-28">Amount</span>
              </SortableHeader>
              <SortableHeader field="balance" align="right">
                <span className="w-28">Balance</span>
              </SortableHeader>
            </tr>
          </thead>
          <tbody>
            {paginatedTransactions.map((transaction) => (
              <tr
                key={transaction.id}
                className="border-b hover:bg-gray-50 transition-colors group"
              >
                <td className="py-3 px-4 text-sm text-gray-600 w-24">
                  {formatDate(transaction.date)}
                </td>
                <td className="py-3 px-4 flex-1 relative">
                  <div className="text-sm text-gray-900 truncate max-w-full">
                    {transaction.description}
                  </div>
                  {/* Tooltip on hover */}
                  <div className="hidden group-hover:block absolute z-10 left-0 top-full mt-1 p-3 bg-gray-900 text-white text-sm rounded shadow-lg max-w-md break-words">
                    {transaction.description}
                  </div>
                </td>
                <td className="py-3 px-4 w-32">
                  {transaction.person_name && (
                    <span className="inline-block bg-blue-100 text-blue-800 text-xs px-2 py-1 rounded truncate max-w-full">
                      {transaction.person_name}
                    </span>
                  )}
                </td>
                <td className="py-3 px-4 w-28">
                  {transaction.phone_number && (
                    <div className="flex items-center gap-1 text-xs text-gray-600">
                      <Phone size={12} />
                      <span className="truncate">{transaction.phone_number}</span>
                    </div>
                  )}
                </td>
                <td className="py-3 px-4 text-right w-28">
                  <div className="flex items-center justify-end space-x-2">
                    {transaction.type?.toLowerCase() === 'credit' ? (
                      <ArrowUpCircle size={16} className="text-green-500" />
                    ) : (
                      <ArrowDownCircle size={16} className="text-red-500" />
                    )}
                    <span
                      className={`font-medium text-sm ${
                        transaction.type?.toLowerCase() === 'credit'
                          ? 'text-green-600'
                          : 'text-red-600'
                      }`}
                    >
                      {formatCurrency(transaction.amount)}
                    </span>
                  </div>
                </td>
                <td className="py-3 px-4 text-right text-sm text-gray-600 w-28">
                  {transaction.balance ? formatCurrency(transaction.balance) : '-'}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Pagination Controls */}
      {totalPages > 1 && (
        <div className="mt-4 flex items-center justify-between border-t pt-4">
          <div className="text-sm text-gray-600">
            Page {currentPage} of {totalPages}
          </div>

          <div className="flex items-center gap-2">
            <button
              onClick={() => handlePageChange(currentPage - 1)}
              disabled={currentPage === 1}
              className={`px-3 py-2 rounded-lg flex items-center gap-1 text-sm ${
                currentPage === 1
                  ? 'bg-gray-100 text-gray-400 cursor-not-allowed'
                  : 'bg-blue-600 text-white hover:bg-blue-700'
              }`}
            >
              <ChevronLeft size={16} />
              Previous
            </button>

            {/* Page numbers */}
            <div className="flex items-center gap-1">
              {Array.from({ length: Math.min(5, totalPages) }, (_, i) => {
                let pageNum;
                if (totalPages <= 5) {
                  pageNum = i + 1;
                } else if (currentPage <= 3) {
                  pageNum = i + 1;
                } else if (currentPage >= totalPages - 2) {
                  pageNum = totalPages - 4 + i;
                } else {
                  pageNum = currentPage - 2 + i;
                }

                return (
                  <button
                    key={pageNum}
                    onClick={() => handlePageChange(pageNum)}
                    className={`px-3 py-2 rounded-lg text-sm ${
                      currentPage === pageNum
                        ? 'bg-blue-600 text-white'
                        : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                    }`}
                  >
                    {pageNum}
                  </button>
                );
              })}
            </div>

            <button
              onClick={() => handlePageChange(currentPage + 1)}
              disabled={currentPage === totalPages}
              className={`px-3 py-2 rounded-lg flex items-center gap-1 text-sm ${
                currentPage === totalPages
                  ? 'bg-gray-100 text-gray-400 cursor-not-allowed'
                  : 'bg-blue-600 text-white hover:bg-blue-700'
              }`}
            >
              Next
              <ChevronRight size={16} />
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

export default TransactionList;
