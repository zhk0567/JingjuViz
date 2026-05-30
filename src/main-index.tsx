import './styles/global.css';
import './styles/showcase.css';
import { createRoot } from 'react-dom/client';
import IndexPage from './IndexPage';

createRoot(document.getElementById('root')!).render(<IndexPage />);
