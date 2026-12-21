import { useIntl } from 'react-intl';
import { Link } from 'react-router-dom';
import { Plug } from '@plone/volto/components/manage/Pluggable';
import Icon from '@plone/volto/components/theme/Icon/Icon';
import rightArrowSVG from '@plone/volto/icons/right-key.svg';
import messages from '../messages';

/**
 * "Pinned pages" in the toolbar's personal menu (rendered app-wide through appExtras).
 */
const PinnedMenuItem = () => {
  const intl = useIntl();
  return (
    <Plug pluggable="toolbar-user-menu" id="pinned-pages">
      <li>
        <Link to="/pinned-pages">
          {intl.formatMessage(messages.pinnedPages)}
          <Icon name={rightArrowSVG} size="24px" />
        </Link>
      </li>
    </Plug>
  );
};

export default PinnedMenuItem;
