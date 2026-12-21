import messages from '../../messages';

export const pinnedPagesSchema = ({ intl }) => ({
  title: intl.formatMessage(messages.pinnedPages),
  fieldsets: [{ id: 'default', title: 'Default', fields: ['title'] }],
  properties: {
    title: {
      title: intl.formatMessage(messages.heading),
      placeholder: intl.formatMessage(messages.pinnedPages),
    },
  },
  required: [],
});
