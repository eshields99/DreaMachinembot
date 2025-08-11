import { AppRegistry } from 'react-native';
import App from './App';
import { name as appName } from './package.json';

if (typeof require !== 'undefined') {
  AppRegistry.registerComponent(appName, () => App);
}

export default App;