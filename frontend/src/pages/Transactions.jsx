import { useState, useEffect } from 'react';
import { getTransactions, getDashboard } from '../services/api';
import Header from '../components/Layout/Header';
import FilterBar from '../components/Dashboard/FilterBar';
import TransactionList from '../components/Dashboard/TransactionList';

const Transactions = () => {
  const [transactions, setTransactions] = useState([]);
  const [filters, setFilters] = useState({});
  const [availableYears, setAvailableYears] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadDashboard();
  }, []);

  useEffect(() => {
    loadTransactions();
  }, [filters]);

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
      setTransactions(response.data);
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
