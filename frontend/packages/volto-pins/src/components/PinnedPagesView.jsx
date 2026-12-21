import { createPortal } from 'react-dom';
import { useIntl } from 'react-intl';
import { useSelector } from 'react-redux';
import { Link, useLocation } from 'react-router-dom';
import { Container as SemanticContainer } from 'semantic-ui-react';
import config from '@plone/volto/registry';
import Helmet from '@plone/volto/helpers/Helmet/Helmet';
import Toolbar from '@plone/volto/components/manage/Toolbar/Toolbar';
import { useClient } from '@plone/volto/hooks/client/useClient';
import PinnedList from './PinnedList';
import messages from '../messages';

/**
 * The signed-in person's own page of pins, at /pinned-pages (linked from the toolbar's personal menu).
 */
const PinnedPagesView = () => {
  const intl = useIntl();
  const { pathname } = useLocation();
  const isClient = useClient();
  const token = useSelector((state) => state.userSession?.token);
  const Container =
    config.getComponent({ name: 'Container' }).component || SemanticContainer;
  const title = intl.formatMessage(messages.pinnedPages);
  return (
    <Container id="page-pinned-pages" className="view-wrapper">
      <Helmet title={title} />
      <h1 className="documentFirstHeading">{title}</h1>
      {token ? (
        <PinnedList idPrefix="page" />
      ) : (
        <p>
          {intl.formatMessage(messages.signIn)}{' '}
          <Link to={`/login?return_url=${pathname}`}>
            {intl.formatMessage(messages.logIn)}
          </Link>
        </p>
      )}
      {isClient &&
        token &&
        createPortal(
          <Toolbar
            pathname={pathname}
            hideDefaultViewButtons
            inner={<span />}
          />,
          document.getElementById('toolbar'),
        )}
    </Container>
  );
};

export default PinnedPagesView;
