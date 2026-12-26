import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { ItemCard } from '../components/marketplace/ItemCard';
import type { ItemSummary } from '../services/marketplace';

vi.mock('../hooks/useWishlist', () => ({
  useWishlist: () => ({
    toggleWishlist: vi.fn(),
  }),
}));

const sampleItem: ItemSummary = {
  id: 'item-123',
  title: 'Casio fx-991CW Scientific Calculator',
  short_description: 'Exam-ready scientific calculator',
  primary_image_url: 'https://res.cloudinary.com/demo/image/upload/v1/casio.jpg',
  category_name: 'Academic',
  category_slug: 'academic',
  category_icon: 'Calculator',
  condition: 'LIKE_NEW',
  brand: 'Casio',
  model_name: 'fx-991CW',
  daily_rental_price: '24.00',
  security_deposit: '0.00',
  availability_status: 'AVAILABLE',
  completed_rental_count: 3,
  is_wishlisted: false,
  pickup_locations: ['Central Library'],
  owner: {
    id: 'owner-1',
    display_name: 'Peer Student',
    avatar: '',
    reputation: 4.9,
    badge: 'Trusted Lender',
    review_count: 4,
    department: 'CSE',
    year_of_study: 3,
  },
  created_at: '2026-11-01T10:00:00Z',
};

describe('ItemCard', () => {
  it('renders item title, category, availability status, and zero deposit', () => {
    const queryClient = new QueryClient();
    const onSelect = vi.fn();

    render(
      <QueryClientProvider client={queryClient}>
        <ItemCard item={sampleItem} onSelect={onSelect} />
      </QueryClientProvider>
    );

    expect(screen.getByText('Casio fx-991CW Scientific Calculator')).toBeInTheDocument();
    expect(screen.getByText('Available')).toBeInTheDocument();
    expect(screen.getByText('Academic')).toBeInTheDocument();

    fireEvent.click(screen.getByText('Casio fx-991CW Scientific Calculator'));
    expect(onSelect).toHaveBeenCalledWith(sampleItem);
  });
});
