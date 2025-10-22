import { useState, useEffect } from 'react';
import { useLocation } from 'react-router-dom';
import { getTransactions, getDashboard } from '../services/api';
import Header from '../components/Layout/Header';
import FilterBar from '../components/Dashboard/FilterBar';
import TransactionList from '../components/Dashboard/TransactionList';

const Transactions = () => {
  const location = useLocation();
  const [transactions, setTransactions] = useState([]);
  const [filters, setFilters] = useState({});
  const [availableYears, setAvailableYears] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filterByIds, setFilterByIds] = useState(null);
  const [filterByCategory, setFilterByCategory] = useState(null);

  useEffect(() => {
    loadDashboard();

    // Check if we have filterByIds from navigation state
    if (location.state?.filterByIds) {
      setFilterByIds(location.state.filterByIds);
    }

    // Check if we have filterByCategory from navigation state
    if (location.state?.filterByCategory) {
      setFilterByCategory(location.state.filterByCategory);
      // Set the category in filters
      setFilters({ category: location.state.filterByCategory });
    }
  }, [location]);

  useEffect(() => {
    loadTransactions();
  }, [filters, filterByIds]);

  const loadDashboard = async () => {
    try {
      const response = await getDashboard();
      setAvailableYears(response.data.available_years || []);
    } catch (error) {
      console.error('Error loading dashboard:', error);
    }
  };

  const loadTransactions = async () => {
    setLoading(true);
    try {
      const response = await getTransactions({
        ...filters,
        transaction_type: filters.type,
        limit: 500,
      });

      let filteredTransactions = response.data;

      // Apply ID filtering if provided (from income/investment cards)
      if (filterByIds && filterByIds.length > 0) {
        filteredTransactions = response.data.filter(t => filterByIds.includes(t.id));
      }

      setTransactions(filteredTransactions);
    } catch (error) {
      console.error('Error loading transactions:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex-1 overflow-auto">
      <Header
        title="All Transactions"
        subtitle="View and filter all your transactions"
      />

      <div className="p-8 space-y-6">
        {filterByIds && (
          <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-blue-900">
                Showing filtered transactions from income/investment category
              </p>
              <p className="text-xs text-blue-700 mt-1">
                {filterByIds.length} transaction{filterByIds.length !== 1 ? 's' : ''} matched
              </p>
            </div>
            <button
              onClick={() => {
                setFilterByIds(null);
                window.history.replaceState({}, document.title);
              }}
              className="btn-secondary text-sm"
            >
              Clear Filter
            </button>
          </div>
        )}

        {filterByCategory && !filterByIds && (
          <div className="bg-purple-50 border border-purple-200 rounded-lg p-4 flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-purple-900">
                Showing transactions for category: {filterByCategory}
              </p>
            </div>
            <button
              onClick={() => {
                setFilterByCategory(null);
                setFilters({});
                window.history.replaceState({}, document.title);
              }}
              className="btn-secondary text-sm"
            >
              Clear Filter
            </button>
          </div>
        )}

        <FilterBar
          filters={filters}
          onFilterChange={setFilters}
          availableYears={availableYears}
        />

        <TransactionList transactions={transactions} loading={loading} />
      </div>
    </div>
  );
};

export default Transactions;
