# 🧪 Testing Strategy — Virale

## Overview

Virale uses a **dual testing approach**: concrete **unit tests** for specific behaviors and **property-based tests** for universal system invariants. This ensures both correctness of individual features and consistency across the entire input space.

| Type | Effort | Framework | Focus |
|------|--------|-----------|-------|
| Unit Tests | 30% | Vitest + React Testing Library | Specific examples, edge cases |
| Property Tests | 70% | Fast-check | Universal behaviors, input coverage |

---

## Testing Stack

| Tool | Purpose |
|------|---------|
| **Vitest** | Test runner (Vite-native, fast) |
| **React Testing Library** | Component rendering & interaction |
| **fast-check** | Property-based testing with random inputs |
| **MSW (Mock Service Worker)** | API mocking for integration tests |
| **jsdom** | Browser environment simulation |

---

## Test Structure

```
tests/
├── unit/
│   ├── components/
│   │   ├── BudgetSlider.test.jsx
│   │   ├── TrendCard.test.jsx
│   │   ├── InfluencerCard.test.jsx
│   │   ├── Navigation.test.jsx
│   │   └── WizardStepper.test.jsx
│   ├── hooks/
│   │   ├── useAuth.test.js
│   │   ├── useTrends.test.js
│   │   └── useInfluencers.test.js
│   ├── services/
│   │   └── api.test.js
│   └── utils/
│       ├── formatters.test.js
│       └── validators.test.js
│
├── property/
│   ├── budgetSlider.property.test.jsx
│   ├── influencerFiltering.property.test.jsx
│   ├── trendDisplay.property.test.jsx
│   ├── wizardState.property.test.jsx
│   ├── navigation.property.test.jsx
│   ├── contentAdaptation.property.test.jsx
│   └── responsiveLayout.property.test.jsx
│
├── integration/
│   ├── campaignCreation.test.jsx
│   ├── dashboardFlow.test.jsx
│   └── fallbackBehavior.test.jsx
│
└── setup.js                    # Test configuration
```

---

## Correctness Properties

These properties define **universal invariants** that must hold for all valid inputs. Each is implemented as a property-based test with **minimum 100 iterations**.

### Property 1: Navigation Consistency

> *For any* valid route navigation, the URL, rendered page, and active nav link must all be consistent.

```javascript
// Feature: virale, Property 1: Navigation consistency across pages
fc.assert(
  fc.property(
    fc.constantFrom('/', '/dashboard', '/trends', '/influencers', '/analytics'),
    (route) => {
      navigate(route);
      expect(window.location.pathname).toBe(route);
      expect(screen.getByTestId(`nav-${routeName}`)).toHaveClass('active');
    }
  ),
  { numRuns: 100 }
);
```

### Property 2: State Persistence Across Navigation

> *For any* page navigation, user session and global filters are preserved.

### Property 3: Budget Slider Real-Time Sync

> *For any* valid budget value (₹5,000–₹500,000), the displayed text matches the slider position with proper `₹X,XXX` formatting.

### Property 4: Budget-Based Influencer Filtering

> *For any* budget value, all displayed influencers must have costs within ±20% of the budget.

```javascript
// Feature: virale, Property 4: Budget-based influencer filtering
fc.assert(
  fc.property(
    fc.integer({ min: 5000, max: 500000 }),
    (budget) => {
      const influencers = getFilteredInfluencers(budget);
      influencers.forEach(inf => {
        expect(inf.cost).toBeGreaterThanOrEqual(budget * 0.8);
        expect(inf.cost).toBeLessThanOrEqual(budget * 1.2);
      });
    }
  ),
  { numRuns: 100 }
);
```

### Property 5: Wizard Progress Preservation

> *For any* step in the wizard (1–5), navigating forward/backward preserves all previously entered data.

### Property 6: Dropdown State Consistency

> *For any* category + state selection, the selections persist throughout the session and all recommendations update accordingly.

### Property 7: Trend Card Completeness

> *For any* trend card, it must contain: badge, title, alignment bar, and timing info.

### Property 8: High-Alignment Emphasis

> *For any* trend with alignment ≥ 90%, visual emphasis (green color) is applied.

### Property 9: Influencer Card Completeness

> *For any* influencer card, it must contain: profile, handle, budget tag, followers, engagement, and niche.

### Property 10: Content Adaptation Core Message

> *For any* input content and market, the adapted content must maintain the core message.

### Property 11: Touch Target Accessibility

> *For any* interactive element on mobile, touch target ≥ 44px in both dimensions.

### Property 12: Card Visual Consistency

> *For any* card component, it must have white background, subtle shadow, and professional border.

### Property 13: Responsive Navigation

> *For any* screen width <768px: hamburger menu. ≥768px: horizontal nav bar.

### Property 14: Campaign Draft Auto-Save

> *For any* input change in the wizard, the draft saves to state within 2 seconds.

### Property 15: Filter Application

> *For any* combination of filters on Trends/Influencers pages, all displayed results match all active criteria.

### Property 16: Header/Footer Visibility

> *For any* screen size, header nav and footer remain visible and properly formatted.

---

## Unit Test Examples

### BudgetSlider

```javascript
describe('BudgetSlider', () => {
  it('renders with default value ₹25,000', () => {
    render(<BudgetSlider value={25000} onChange={() => {}} />);
    expect(screen.getByText('₹25,000')).toBeInTheDocument();
  });

  it('displays tick marks at specified intervals', () => {
    render(<BudgetSlider ticks={[5000, 50000, 500000]} />);
    expect(screen.getByText('₹5K')).toBeInTheDocument();
    expect(screen.getByText('₹50K')).toBeInTheDocument();
    expect(screen.getByText('₹5L')).toBeInTheDocument();
  });

  it('clamps values to valid range', () => {
    const onChange = vi.fn();
    render(<BudgetSlider min={5000} max={500000} onChange={onChange} />);
    // Slider should not allow values outside range
  });
});
```

### TrendCard

```javascript
describe('TrendCard', () => {
  it('renders all required elements', () => {
    render(<TrendCard trend={sampleTrend} />);
    expect(screen.getByText('Fitness Trend')).toBeInTheDocument(); // badge
    expect(screen.getByText('#VerãoFitness Challenge')).toBeInTheDocument(); // title
    expect(screen.getByRole('progressbar')).toBeInTheDocument(); // alignment bar
    expect(screen.getByText(/Mumbai/)).toBeInTheDocument(); // timing
  });

  it('applies green color for alignment ≥ 90%', () => {
    render(<TrendCard trend={{ ...sampleTrend, alignmentPercentage: 92 }} />);
    const bar = screen.getByRole('progressbar');
    expect(bar).toHaveClass('high-alignment');
  });
});
```

### Silent Fallback

```javascript
describe('API Client Fallback', () => {
  it('returns fallback data silently when API fails', async () => {
    server.use(rest.get('/trends', (req, res, ctx) => res(ctx.status(500))));

    const data = await api.request('/trends?state=maharashtra');

    expect(data).toBeDefined();
    expect(data).toEqual(fallbackTrends); // Returns fallback, no error thrown
  });

  it('queues mutations for later sync', async () => {
    server.use(rest.post('/campaigns', (req, res, ctx) => res(ctx.status(500))));

    await api.request('/campaigns', { method: 'POST', body: campaignData });

    expect(localStorage.getItem('pendingQueue')).toContain('campaigns');
  });
});
```

---

## Running Tests

```bash
# Run all tests
npm test

# Run with coverage
npm run test:coverage

# Run only property tests
npm test -- --grep "Property"

# Run specific test file
npm test -- tests/unit/components/BudgetSlider.test.jsx

# Watch mode
npm run test:watch
```

---

## CI/CD Integration

```yaml
# .github/workflows/test.yml
name: Test & Deploy
on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: '20'
      - run: npm ci
      - run: npm test -- --coverage
      - run: npm run build
```

---

## Coverage Targets

| Metric | Target |
|--------|--------|
| Statements | ≥ 80% |
| Branches | ≥ 75% |
| Functions | ≥ 85% |
| Lines | ≥ 80% |
| Property tests | 100 iterations minimum each |
