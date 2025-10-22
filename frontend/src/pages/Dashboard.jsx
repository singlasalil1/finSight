import { useState, useEffect } from 'react';
import { getDashboard, getTransactions } from '../services/api';
import Header from '../components/Layout/Header';
import SummaryCards from '../components/Dashboard/SummaryCards';
import IncomeInvestmentCards from '../components/Dashboard/IncomeInvestmentCards';
import FilterBar from '../components/Dashboard/FilterBar';
import TransactionList from '../components/Dashboard/TransactionList';

const Dashboard = () => {
  const [summary, setSummary] = useState(null);
  const [transactions, setTransactions] = useState([]);
  const [filters, setFilters] = useState({});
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
      setSummary(response.data);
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
        limit: 100,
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
        title="Dashboard"
        subtitle="Overview of your financial transactions"
      />

      <div className="p-8 space-y-6">
        <SummaryCards summary={summary} />

        <IncomeInvestmentCards />

        <FilterBar
          filters={filters}
          onFilterChange={setFilters}
          availableYears={summary?.available_years || []}
        />

        <TransactionList transactions={transactions} loading={loading} />
      </div>
    </div>
  );
};

export default Dashboard;
