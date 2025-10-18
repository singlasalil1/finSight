import { useState, useEffect } from 'react';
import Header from '../components/Layout/Header';
import PersonList from '../components/PersonView/PersonList';

const PersonView = () => {
  const [vendors, setVendors] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadVendors();
  }, []);

  const loadVendors = async () => {
    setLoading(true);
    try {
      const response = await fetch('http://localhost:8000/api/transactions/vendors/summary');
      const data = await response.json();
      setVendors(data);
    } catch (error) {
      console.error('Error loading vendors:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex-1 overflow-auto">
      <Header
        title="People & Vendors"
        subtitle="Track transactions with individuals and businesses"
      />

      <div className="p-8">
        <PersonList vendors={vendors} loading={loading} />
      </div>
    </div>
  );
};

export default PersonView;
