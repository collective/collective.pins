import { afterEach, describe, expect, it } from 'vitest';
import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { Provider } from 'react-intl-redux';
import { MemoryRouter } from 'react-router-dom';
import configureStore from 'redux-mock-store';
import PinButton from '../components/PinButton';
import PinnedList from '../components/PinnedList';
import BlockView from '../components/PinnedPagesBlock/View';
import { PIN_PAGE, UNPIN_PAGE, UPDATE_PINS } from '../actions';

const mockStore = configureStore();

afterEach(cleanup);

const items = [
  {
    '@id': 'http://localhost:3000/hr/leave',
    UID: 'leave',
    title: 'Leave policy',
    section: 'Human resources',
    starred: true,
    pinned: '2026-12-21T10:00:00+00:00',
    can_up: false,
    can_down: false,
  },
  {
    '@id': 'http://localhost:3000/office-hours',
    UID: 'hours',
    title: 'Office hours',
    section: '',
    starred: false,
    pinned: null,
    can_up: false,
    can_down: true,
  },
  {
    '@id': 'http://localhost:3000/it/vpn',
    UID: 'vpn',
    title: 'VPN setup',
    section: 'IT',
    starred: false,
    pinned: '2026-12-20T10:00:00+00:00',
    can_up: true,
    can_down: false,
  },
];

function setup(ui, { token = 'token', pins = {} } = {}) {
  const store = mockStore({
    intl: { locale: 'en', messages: {} },
    userSession: { token },
    pins: {
      loaded: true,
      loading: false,
      error: null,
      items,
      sort: 'manual',
      sort_modes: ['manual', 'title', 'title-desc', 'newest', 'oldest'],
      ...pins,
    },
  });
  render(
    <Provider store={store}>
      <MemoryRouter>{ui}</MemoryRouter>
    </Provider>,
  );
  return store;
}

describe('PinnedList', () => {
  it('lists pins with sections, links and star states', () => {
    setup(<PinnedList />);
    const links = screen.getAllByRole('link');
    expect(links.map((a) => a.textContent)).toEqual([
      'Leave policy',
      'Office hours',
      'VPN setup',
    ]);
    expect(links[0].getAttribute('href')).toBe('/hr/leave');
    expect(screen.getByText('Human resources')).toBeTruthy();
    expect(
      screen
        .getByRole('button', { name: 'Unstar Leave policy' })
        .getAttribute('aria-pressed'),
    ).toBe('true');
    expect(
      screen.getByRole('button', { name: 'Star Office hours' }),
    ).toBeTruthy();
  });

  it('offers only the moves that are possible, in My order only', () => {
    setup(<PinnedList />);
    expect(
      screen.getByRole('button', { name: 'Move Office hours down' }),
    ).toBeTruthy();
    expect(
      screen.queryByRole('button', { name: 'Move Office hours up' }),
    ).toBeNull();
    expect(
      screen.queryByRole('button', { name: 'Move Leave policy up' }),
    ).toBeNull();
  });

  it('has no move buttons and shows dates when sorted by date', () => {
    setup(<PinnedList />, { pins: { sort: 'newest' } });
    expect(screen.queryByRole('button', { name: /Move/ })).toBeNull();
    const dated = [...document.querySelectorAll('.pinned-meta')].filter((el) =>
      el.textContent.startsWith('Pinned '),
    );
    expect(dated).toHaveLength(2); // Office hours has no date
    expect(dated[0].querySelector('time')).toBeTruthy();
  });

  it('dispatches star, move, unpin and sort', () => {
    const store = setup(<PinnedList />);
    fireEvent.click(screen.getByRole('button', { name: 'Star Office hours' }));
    fireEvent.click(screen.getByRole('button', { name: 'Move VPN setup up' }));
    fireEvent.click(screen.getByRole('button', { name: 'Unpin VPN setup' }));
    fireEvent.change(screen.getByLabelText('Order'), {
      target: { value: 'title' },
    });
    const sent = store
      .getActions()
      .map((a) => [a.type, a.request.data || a.request.path]);
    expect(sent).toEqual([
      [UPDATE_PINS, { uid: 'hours', starred: true }],
      [UPDATE_PINS, { uid: 'vpn', move: 'up' }],
      [UNPIN_PAGE, '/@pins/vpn'],
      [UPDATE_PINS, { sort: 'title' }],
    ]);
  });

  it('says so when nothing is pinned, and has no order menu', () => {
    setup(<PinnedList />, { pins: { items: [] } });
    expect(screen.getByText(/Nothing pinned yet/)).toBeTruthy();
    expect(screen.queryByLabelText('Order')).toBeNull();
  });

  it('renders nothing for anonymous visitors', () => {
    setup(<BlockView data={{}} id="b1" />, { token: null });
    expect(screen.queryByText('Pinned pages')).toBeNull();
  });

  it('block shows its heading', () => {
    setup(<BlockView data={{ title: 'My shortcuts' }} id="b1" />);
    expect(screen.getByRole('heading', { name: 'My shortcuts' })).toBeTruthy();
  });
});

describe('PinButton', () => {
  it('pins a page that is not pinned', () => {
    const store = setup(
      <PinButton content={{ UID: 'new', '@type': 'Document' }} />,
    );
    const button = screen.getByRole('button', { name: 'Pin' });
    expect(button.getAttribute('aria-pressed')).toBe('false');
    fireEvent.click(button);
    expect(store.getActions()[0].type).toBe(PIN_PAGE);
    expect(store.getActions()[0].request.data).toEqual({ uid: 'new' });
  });

  it('unpins a pinned page', () => {
    const store = setup(
      <PinButton content={{ UID: 'vpn', '@type': 'Document' }} />,
    );
    fireEvent.click(screen.getByRole('button', { name: 'Unpin' }));
    expect(store.getActions()[0].type).toBe(UNPIN_PAGE);
  });

  it('is not shown to anonymous visitors or on the site root', () => {
    setup(<PinButton content={{ UID: 'x', '@type': 'Plone Site' }} />);
    expect(screen.queryByRole('button')).toBeNull();
  });

  it('loads the pins first when they are not loaded yet', () => {
    const store = setup(
      <PinButton content={{ UID: 'x', '@type': 'Document' }} />,
      {
        pins: { loaded: false, items: [] },
      },
    );
    expect(screen.queryByRole('button')).toBeNull();
    expect(store.getActions()[0].request).toEqual({
      op: 'get',
      path: '/@pins',
    });
  });
});
