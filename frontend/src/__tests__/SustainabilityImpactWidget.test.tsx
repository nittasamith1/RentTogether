import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import { SustainabilityImpactWidget } from '../components/sustainability/SustainabilityImpactWidget';

describe('SustainabilityImpactWidget', () => {
  it('renders loading skeleton placeholder while fetching', () => {
    const { container } = render(<SustainabilityImpactWidget impact={undefined} isLoading />);
    expect(container.querySelector('.animate-pulse')).toBeInTheDocument();
  });

  it('displays exact database-backed savings, rentals, waste, and contribution percentile', () => {
    render(
      <SustainabilityImpactWidget
        impact={{
          active_rentals: 0,
          completed_rentals: 1,
          money_saved_inr: 1580.44,
          waste_avoided_kg: 1.2,
          co2_saved_kg: 2.52,
          trees_equivalent: 0.12,
          contribution_percentile: 50,
          category_breakdown: [],
        }}
      />
    );

    expect(screen.getByText('50%')).toBeInTheDocument();
    expect(screen.getByText(/1,580\.44/)).toBeInTheDocument();
    expect(screen.getByText(/1 completed rental/)).toBeInTheDocument();
    expect(screen.getByText(/1\.2 kg embodied waste/)).toBeInTheDocument();
  });
});
