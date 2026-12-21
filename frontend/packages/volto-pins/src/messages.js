import { defineMessages } from 'react-intl';

export default defineMessages({
  pinnedPages: { id: 'Pinned pages', defaultMessage: 'Pinned pages' },
  pin: { id: 'Pin', defaultMessage: 'Pin' },
  unpin: { id: 'Unpin', defaultMessage: 'Unpin' },
  pinTitle: {
    id: 'Keep this page in your Pinned pages',
    defaultMessage: 'Keep this page in your Pinned pages',
  },
  unpinTitle: {
    id: 'Remove this page from your Pinned pages',
    defaultMessage: 'Remove this page from your Pinned pages',
  },
  starPage: { id: 'Star {title}', defaultMessage: 'Star {title}' },
  unstarPage: { id: 'Unstar {title}', defaultMessage: 'Unstar {title}' },
  moveUp: { id: 'Move {title} up', defaultMessage: 'Move {title} up' },
  moveDown: { id: 'Move {title} down', defaultMessage: 'Move {title} down' },
  unpinPage: { id: 'Unpin {title}', defaultMessage: 'Unpin {title}' },
  pinnedOn: { id: 'Pinned {date}', defaultMessage: 'Pinned {date}' },
  order: { id: 'Order', defaultMessage: 'Order' },
  sort_manual: { id: 'My order', defaultMessage: 'My order' },
  sort_title: { id: 'Name, A to Z', defaultMessage: 'Name, A to Z' },
  'sort_title-desc': { id: 'Name, Z to A', defaultMessage: 'Name, Z to A' },
  sort_newest: {
    id: 'Pinned, newest first',
    defaultMessage: 'Pinned, newest first',
  },
  sort_oldest: {
    id: 'Pinned, oldest first',
    defaultMessage: 'Pinned, oldest first',
  },
  empty: {
    id: 'Nothing pinned yet. Use Pin on any page to keep it here.',
    defaultMessage: 'Nothing pinned yet. Use Pin on any page to keep it here.',
  },
  signIn: {
    id: 'Sign in to see your pinned pages.',
    defaultMessage: 'Sign in to see your pinned pages.',
  },
  logIn: { id: 'Log in', defaultMessage: 'Log in' },
  blockHint: {
    id: 'Each signed-in visitor sees their own pinned pages here. Visitors who are not signed in see nothing.',
    defaultMessage:
      'Each signed-in visitor sees their own pinned pages here. Visitors who are not signed in see nothing.',
  },
  heading: { id: 'Heading', defaultMessage: 'Heading' },
  couldNotLoad: {
    id: 'Your pinned pages could not be loaded.',
    defaultMessage: 'Your pinned pages could not be loaded.',
  },
});
