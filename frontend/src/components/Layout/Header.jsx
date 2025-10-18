const Header = ({ title, subtitle }) => {
  return (
    <div className="bg-white border-b px-8 py-6">
      <h2 className="text-3xl font-bold text-gray-900">{title}</h2>
      {subtitle && <p className="text-gray-600 mt-1">{subtitle}</p>}
    </div>
  );
};

export default Header;
