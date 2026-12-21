import type { ConfigType } from '@plone/registry';
import installSettings from './config/settings';
import PinButton from './components/PinButton';
import PinnedMenuItem from './components/PinnedMenuItem';
import PinnedPagesView from './components/PinnedPagesView';
import PinnedPagesBlockView from './components/PinnedPagesBlock/View';
import PinnedPagesBlockEdit from './components/PinnedPagesBlock/Edit';
import { pinnedPagesSchema } from './components/PinnedPagesBlock/schema';
import pins from './reducer';
import pinSVG from './icons/pin.svg';
import './theme/pins.css';

export * from './actions';
export { default as PinnedList } from './components/PinnedList';
export { PinButton, PinnedPagesView };

function applyConfig(config: ConfigType) {
  installSettings(config);

  config.addonReducers = { ...config.addonReducers, pins };

  config.registerSlotComponent({
    slot: 'aboveContent',
    name: 'pinButton',
    component: PinButton,
  });

  config.addonRoutes = [
    ...(config.addonRoutes || []),
    { path: '/pinned-pages', component: PinnedPagesView },
  ];

  config.settings.appExtras = [
    ...(config.settings.appExtras || []),
    { match: '', component: PinnedMenuItem },
  ];

  config.blocks.blocksConfig.pinnedPages = {
    id: 'pinnedPages',
    title: 'Pinned pages',
    icon: pinSVG,
    group: 'common',
    view: PinnedPagesBlockView,
    edit: PinnedPagesBlockEdit,
    blockSchema: pinnedPagesSchema,
    restricted: false,
    mostUsed: false,
    sidebarTab: 1,
  };

  return config;
}

export default applyConfig;
