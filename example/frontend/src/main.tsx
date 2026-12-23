import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import { ReservationScreen } from './ReservationScreen';
import './styles.css';

const container = document.getElementById('root');

if (container === null) {
  throw new Error('Elemento #root ausente em index.html');
}

createRoot(container).render(
  <StrictMode>
    <ReservationScreen />
  </StrictMode>,
);
