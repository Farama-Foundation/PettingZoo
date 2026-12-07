# Release Notes

## PettingZoo 1.28.0

*Released on 2026-11-30 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.28.0) - [PyPI](https://pypi.org/project/pettingzoo/1.28.0/)*

<h2>PettingZoo 1.28.0 release note</h2>
<p>This release adds native PettingZoo ports of selected SuperSuit wrappers for observation preprocessing, action handling, reward clipping, and more. It also adds a configurable center obstacle to Pursuit, updates Multiwalker to <code>multiwalker_v10</code> to fix its time-limit signals, and raises the minimum supported Python version to 3.11.</p>
<h2>Breaking changes</h2>
<ul>
<li>Dropped Python 3.10 support. The minimum supported Python version is now 3.11. (<a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="5772905641" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1508" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1508/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1508">#1508</a>)</li>
<li>Updated Multiwalker to <code>multiwalker_v10</code> to correct how it signals episode time limits. Update imports and environment IDs that reference <code>multiwalker_v9</code>. (<a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="5688220234" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1499" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1499/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1499">#1499</a>)</li>
</ul>
<h2>New features and improvements</h2>
<ul>
<li>Added native observation wrappers for agent indicators, dtype conversion, reshaping, color reduction, and rescaling. (<a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="5240281536" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1425" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1425/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1425">#1425</a>, <a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="5246395034" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1426" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1426/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1426">#1426</a>, <a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="5250881930" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1427" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1427/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1427">#1427</a>, <a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="5250882616" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1428" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1428/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1428">#1428</a>, <a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="5250883429" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1429" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1429/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1429">#1429</a>)</li>
<li>Added native observation wrappers for max observations, padding, frame stacking, flattening, and observation delay. (<a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="5250883999" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1430" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1430/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1430">#1430</a>, <a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="5250886730" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1433" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1433/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1433">#1433</a>, <a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="5646862049" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1490" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1490/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1490">#1490</a>, <a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="5775269792" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1509" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1509/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1509">#1509</a>, <a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="5775284887" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1513" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1513/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1513">#1513</a>)</li>
<li>Added native wrappers for sticky actions, action scaling, action-space padding, and frame skipping. (<a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="5250884732" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1431" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1431/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1431">#1431</a>, <a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="5250886015" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1432" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1432/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1432">#1432</a>, <a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="5605973525" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1488" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1488/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1488">#1488</a>, <a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="5729671199" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1505" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1505/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1505">#1505</a>)</li>
<li>Added native wrappers that replace NaN actions with zeros, no-ops, or random actions. (<a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="5605560222" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1487" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1487/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1487">#1487</a>, <a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="5651172831" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1491" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1491/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1491">#1491</a>, <a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="5651244595" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1492" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1492/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1492">#1492</a>)</li>
<li>Added native reward clipping and Parallel black-death wrappers. Extended <code>ClipOutOfBoundsWrapper</code> to support Parallel environments. (<a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="5354884000" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1448" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1448/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1448">#1448</a>, <a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="5663589614" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1493" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1493/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1493">#1493</a>, <a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="5625757108" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1489" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1489/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1489">#1489</a>)</li>
<li>Made the size of Pursuit’s center obstacle configurable. (<a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="4851836011" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1393" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1393/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1393">#1393</a>)</li>
</ul>
<h2>Bug fixes</h2>
<ul>
<li>Allowed non-string agent IDs in <code>aec_to_parallel</code> and fixed empty step results in turn-based Parallel conversions. (<a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="6054275808" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1528" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1528/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1528">#1528</a>, <a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="5363290590" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1452" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1452/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1452">#1452</a>)</li>
<li>Corrected rewards for drawn Go games and preserved Tic-Tac-Toe state when copying the environment. (<a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="6170937263" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1536" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1536/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1536">#1536</a>, <a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="5211389458" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1424" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1424/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1424">#1424</a>)</li>
<li>Preserved recorded video frames when renderers reuse their output buffers and simplified error reporting when <code>RecordVideo</code> cannot be constructed. (<a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="6182402643" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1537" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1537/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1537">#1537</a>, <a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="5184980438" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1422" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1422/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1422">#1422</a>)</li>
<li>Fixed saving single-channel images with <code>save_observation</code>. (<a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="5853309029" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1519" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1519/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1519">#1519</a>)</li>
<li>Fixed <code>CaptureStdoutWrapper</code> mutating shared environment metadata, rejected invalid <code>AgentIndicator</code> names in <code>type_only</code> mode, and fixed observation rescaling for wide finite <code>float64</code> bounds. (<a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="5318272953" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1439" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1439/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1439">#1439</a>, <a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="5374169580" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1454" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1454/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1454">#1454</a>, <a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="5412746396" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1457" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1457/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1457">#1457</a>)</li>
<li>Preserved deterministic seeding across episodes when calling <code>reset(seed=0)</code> and rejected non-positive episode counts in the MultiEpisode wrappers. (<a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="5343764993" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1440" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1440/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1440">#1440</a>, <a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="5171702677" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1421" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1421/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1421">#1421</a>)</li>
<li>Updated <code>average_total_reward</code> to honor action masks. (<a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="5444791963" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1462" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1462/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1462">#1462</a>)</li>
<li>Improved API and seed tests to check reset outputs, respect action masks from <code>info</code>, run the requested number of cycles, and compare action spaces across agents. Fixed test handling of AEC <code>step()</code> and removed spurious warnings for dictionary observation spaces. (<a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="5853390743" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1520" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1520/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1520">#1520</a>, <a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="5604844831" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1486" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1486/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1486">#1486</a>, <a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="5296016157" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1437" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1437/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1437">#1437</a>, <a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="5444834548" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1463" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1463/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1463">#1463</a>, <a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="5444922007" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1464" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1464/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1464">#1464</a>, <a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="4839570874" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1391" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1391/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1391">#1391</a>)</li>
</ul>
<h2>Documentation updates</h2>
<ul>
<li>Clarified Go’s 17-plane observation, how rewards accumulate in AEC environments, and when <code>env.agents</code> becomes empty after termination. (<a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="6059198669" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1529" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1529/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1529">#1529</a>, <a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="5813235162" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1518" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1518/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1518">#1518</a>, <a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="5091937006" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1414" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1414/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1414">#1414</a>)</li>
<li>Corrected the action-masking tutorial to declare a dictionary observation space and documented the SMAC installation blocker. (<a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="5604775317" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1485" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1485/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1485">#1485</a>, <a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="6002477427" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1525" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1525/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1525">#1525</a>)</li>
<li>Added a scripted Cooperative Pong policy and demo, updated the Multiwalker demo to use a trained policy, and refreshed Pursuit’s rendering and demo. (<a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="5374581077" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1455" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1455/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1455">#1455</a>, <a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="5381285069" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1456" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1456/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1456">#1456</a>, <a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="5352804671" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1446" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1446/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1446">#1446</a>)</li>
<li>Added accessible copy buttons to code blocks, improved the favicon on high-DPI displays, and made the homepage logo readable in dark mode. (<a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="6124150794" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1533" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1533/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1533">#1533</a>, <a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="6535408475" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1556" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1556/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1556">#1556</a>, <a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="6538749431" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1557" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1557/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1557">#1557</a>)</li>
<li>Added automated documentation link checking and updated docs CI to use Python 3.12. (<a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="5350072529" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1445" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1445/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1445">#1445</a>, <a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="5350072075" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1444" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1444/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1444">#1444</a>)</li>
</ul>
<h2>Contributors</h2>
<p>Thanks to <a class="user-mention notranslate" data-hovercard-type="organization" data-hovercard-url="/orgs/antonsoo/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/antonsoo">@antonsoo</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/aroraanushri/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/aroraanushri">@aroraanushri</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/AryanRG/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/AryanRG">@AryanRG</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/BolunDai0216/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/BolunDai0216">@BolunDai0216</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/deavgprime/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/deavgprime">@deavgprime</a>,<br>
<a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/DenisDrobyshev/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/DenisDrobyshev">@DenisDrobyshev</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/Doribelove/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/Doribelove">@Doribelove</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/emecii/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/emecii">@emecii</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/huxiaoyi-ovo/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/huxiaoyi-ovo">@huxiaoyi-ovo</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/itzzdev09/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/itzzdev09">@itzzdev09</a>,<br>
<a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/jyotirmaypaliwal/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/jyotirmaypaliwal">@jyotirmaypaliwal</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/laulauraluo/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/laulauraluo">@laulauraluo</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/mmporong/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/mmporong">@mmporong</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/Mohammad2460/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/Mohammad2460">@Mohammad2460</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/mottopanikeiku/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/mottopanikeiku">@mottopanikeiku</a>,<br>
<a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/paranoa233/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/paranoa233">@paranoa233</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/quinnarnold/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/quinnarnold">@quinnarnold</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/raashish1601/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/raashish1601">@raashish1601</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/rakhimovv/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/rakhimovv">@rakhimovv</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/sb123sb123/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/sb123sb123">@sb123sb123</a>,<br>
<a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/tandede/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/tandede">@tandede</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/teddytennant/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/teddytennant">@teddytennant</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/Trenza1ore/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/Trenza1ore">@Trenza1ore</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/tzh476/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/tzh476">@tzh476</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/vintcessun/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/vintcessun">@vintcessun</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/yunyv/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/yunyv">@yunyv</a>,<br>
and <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/yurekami/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/yurekami">@yurekami</a> for their merged pull requests, and to <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/jkterry1/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/jkterry1">@jkterry1</a> and<br>
<a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/virgilt/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/virgilt">@virgilt</a> for co-authoring changes.</p>
<p><strong>Full Changelog:</strong> <a class="commit-link" href="https://github.com/Farama-Foundation/PettingZoo/compare/1.27.0...1.28.0"><tt>1.27.0...1.28.0</tt></a></p>

## PettingZoo 1.27.0

*Released on 2026-08-13 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.27.0) - [PyPI](https://pypi.org/project/pettingzoo/1.27.0/)*

<h2>PettingZoo 1.27.0 release note</h2>
<p>This release adds <code>RecordVideo</code> wrappers, a Gymnasium-style environment registry, pygame rendering for Hanabi, and <code>state()</code> support for the Pursuit environment.</p>
<p>This release also removes the <code>gin_rummy</code> environment, drops support for Python 3.9, and deprecates the old environment creation API.</p>
<h2>Breaking changes</h2>
<ul>
<li><code>gin_rummy</code> was removed from PettingZoo (<a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="4869248453" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1397" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1397/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1397">#1397</a>).</li>
<li>Support for Python 3.9 was removed (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1375">https://github.com/Farama-Foundation/PettingZoo/pull/1375</a>).</li>
<li>The old environment creation API was deprecated in favor of the new environment registry (<a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="4928559870" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1403" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1403/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1403">#1403</a>).</li>
<li>Knights Archers Zombies was updated to v11 (<a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="3032066002" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1297" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1297/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1297">#1297</a>).</li>
</ul>
<h2>New features and improvements</h2>
<ul>
<li><code>RecordVideo</code> wrappers were added (<a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="3349536514" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1306" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1306/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1306">#1306</a>).</li>
<li>A Gymnasium-style environment registry was added (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1388">https://github.com/Farama-Foundation/PettingZoo/pull/1388</a>).</li>
<li>Pygame rendering was added to Hanabi (<a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="4810674181" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1380" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1380/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1380">#1380</a>).</li>
<li><code>state()</code> support was added to the Pursuit environment (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1342">https://github.com/Farama-Foundation/PettingZoo/pull/1342</a>).</li>
<li>An evolved Knights Archers Zombies policy demo was added (<a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="4818099907" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1384" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1384/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1384">#1384</a>).</li>
<li>Environment startup was improved by replacing <code>pygame.init()</code> with per-subsystem initialization (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1343">https://github.com/Farama-Foundation/PettingZoo/pull/1343</a>).</li>
<li>Drone Swarm RL (AirSim + Stable-Baselines3) was added to the third-party environments (<a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="4981043843" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1406" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1406/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1406">#1406</a>).</li>
</ul>
<h2>Bug fixes</h2>
<ul>
<li>Environment registry IDs were normalized to use the <code>-v[version]</code> format (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1390">https://github.com/Farama-Foundation/PettingZoo/pull/1390</a>).</li>
<li><code>parallel_api_test</code> was updated to accept action spaces with shapes other than <code>Discrete</code> (<a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="3588453435" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1313" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1313/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1313">#1313</a>).</li>
<li>Issues with the Custom Environment tutorial were fixed (<a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="3834580685" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1324" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1324/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1324">#1324</a>).</li>
<li>The Custom Environment tutorial action masks were fixed to use <code>np.int8</code> (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1339">https://github.com/Farama-Foundation/PettingZoo/pull/1339</a>).</li>
<li>A broken pygame initialization test for Knights Archers Zombies was fixed (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1369">https://github.com/Farama-Foundation/PettingZoo/pull/1369</a>).</li>
</ul>
<h2>Documentation updates</h2>
<ul>
<li>Documentation and tutorials were updated to use the new environment registry (<a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="4931614830" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1404" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1404/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1404">#1404</a>).</li>
<li>MAgent and MPE users are now directed to MAgent2 and MPE2 on the documentation site (<a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="5106272674" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1417" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1417/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1417">#1417</a>).</li>
<li>The Hanabi observation layout documentation was corrected (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1368">https://github.com/Farama-Foundation/PettingZoo/pull/1368</a>).</li>
<li>Chip information in the Texas Hold'em environment documentation was clarified (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1316">https://github.com/Farama-Foundation/PettingZoo/pull/1316</a>).</li>
<li>The third-party dilemmas environment documentation was updated (<a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="4512808842" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1337" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1337/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1337">#1337</a>).</li>
<li>The Stable-Baselines3 Connect Four documentation link was fixed (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1325">https://github.com/Farama-Foundation/PettingZoo/pull/1325</a>).</li>
</ul>
<h2>Contributors</h2>
<p>This release includes contributions from: <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/b10902118/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/b10902118">@b10902118</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/BolunDai0216/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/BolunDai0216">@BolunDai0216</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/discobot/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/discobot">@discobot</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/dm-ackerman/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/dm-ackerman">@dm-ackerman</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/duncan-hintz/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/duncan-hintz">@duncan-hintz</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/jkterry1/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/jkterry1">@jkterry1</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/Kayzwer/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/Kayzwer">@Kayzwer</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/Lauqz/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/Lauqz">@Lauqz</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/mfornet/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/mfornet">@mfornet</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/mrochk/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/mrochk">@mrochk</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/Nikelroid/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/Nikelroid">@Nikelroid</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/nightly/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/nightly">@nightly</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/RewardGuard/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/RewardGuard">@RewardGuard</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/teddytennant/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/teddytennant">@teddytennant</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/Trenza1ore/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/Trenza1ore">@Trenza1ore</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/tzh476/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/tzh476">@tzh476</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/virgilt/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/virgilt">@virgilt</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/Wovchena/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/Wovchena">@Wovchena</a></p>
<p><strong>Full Changelog</strong>: <a class="commit-link" href="https://github.com/Farama-Foundation/PettingZoo/compare/1.26.1...1.27.0"><tt>1.26.1...1.27.0</tt></a></p>

## PettingZoo 1.26.1

*Released on 2026-04-27 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.26.1) - [PyPI](https://pypi.org/project/pettingzoo/1.26.1/)*

<h2>PettingZoo 1.26.1 release note</h2>
<p>This is a patch release for PettingZoo addressing dependency updates.</p>
<h2>Dependency updates</h2>
<ul>
<li>Updated Ray dependency in tutorials from 2.7.0 to 2.55.0 (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1329">https://github.com/Farama-Foundation/PettingZoo/pull/1329</a>).</li>
</ul>
<p><strong>Full Changelog</strong>: <a class="commit-link" href="https://github.com/Farama-Foundation/PettingZoo/compare/1.26.0...1.26.1"><tt>1.26.0...1.26.1</tt></a></p>

## PettingZoo 1.26.0

*Released on 2026-04-26 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.26.0) - [PyPI](https://pypi.org/project/pettingzoo/1.26.0/)*

<h2>PettingZoo 1.26.0 release note</h2>
<p>This is a maintenance release for PettingZoo, adding support for <code>Python 3.13</code> and <code>Python 3.14</code>.</p>
<p>This release also removes the deprecated MPE environments from PettingZoo. MPE environments are now maintained in the package <a href="http://mpe2.farama.org" rel="nofollow">MPE2</a>.</p>
<h2>Breaking changes</h2>
<ul>
<li>MPE environments were removed from PettingZoo.</li>
<li>Waterworld was removed from PettingZoo.</li>
</ul>
<h2>New features and improvements</h2>
<ul>
<li>Support for Python 3.13 and Python 3.14 was added.</li>
<li>Python 3.13 and Python 3.14 were added to CI workflows.</li>
<li>Dependency on the unmaintained <code>pygame</code> package was replaced with <code>pygame-ce</code>.</li>
<li>Cooperative Pong updated to v6 (<a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="3005858294" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1292" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1292/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1292">#1292</a>).</li>
<li>Type hinting added to Atari environments (<a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="2998115910" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1285" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1285/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1285">#1285</a>).</li>
</ul>
<h2>Bug fixes</h2>
<ul>
<li>Updated Tune <code>local_dir</code> to <code>storage_path</code> (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1311">https://github.com/Farama-Foundation/PettingZoo/pull/1311</a>).</li>
<li>Fixed CleanRL Advanced PPO video recording by replacing RecordVideo with a custom RGB recorder (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1317">https://github.com/Farama-Foundation/PettingZoo/pull/1317</a>).</li>
</ul>
<h2>Documentation updates</h2>
<ul>
<li>Maintainer information updated (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1309">https://github.com/Farama-Foundation/PettingZoo/pull/1309</a>).</li>
<li>MPE documentation updated to reflect migration to <code>mpe2</code>.</li>
</ul>
<h2>Contributors</h2>
<p>This release includes contributions from: <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/virgilt/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/virgilt">@virgilt</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/mwydmuch/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/mwydmuch">@mwydmuch</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/dm-ackerman/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/dm-ackerman">@dm-ackerman</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/David-GERARD/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/David-GERARD">@David-GERARD</a></p>
<p><strong>Full Changelog</strong>: <a class="commit-link" href="https://github.com/Farama-Foundation/PettingZoo/compare/1.25.0...1.26.0"><tt>1.25.0...1.26.0</tt></a></p>

## PettingZoo 1.25.0

*Released on 2025-04-22 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.25.0) - [PyPI](https://pypi.org/project/pettingzoo/1.25.0/)*

<h2>PettingZoo 1.25.0 release note</h2>
<p>In this release of PettingZoo, we have introduced support for <code>python 3.12</code>, <code>gymnasium&gt;=1.0.0</code>, and <code>agilerl&gt;=2.0.0</code>. We have deprecated <code>python 3.8</code>, and added warnings to prepare the future transfer of the MPE environments to the package <a href="http://mpe2.farama.org" rel="nofollow">MPE2</a> in a future release.</p>
<p>We have worked on implementing bug fixes since the last release in January 2024.</p>
<p>PettingZoo 1.25.0 coincides with a new release of <a href="https://github.com/Farama-Foundation/SuperSuit">Supersuit</a>.</p>
<h2>Breaking changes</h2>
<ul>
<li>Class <code>agent_selector</code> was renamed <code>AgentSelector</code> (<a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="2198564222" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1194" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1194/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1194">#1194</a>).</li>
<li>Python 3.8 is no longer supported (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1246">https://github.com/Farama-Foundation/PettingZoo/pull/1246</a>).</li>
<li>Update gymnasium to &gt;=1.0.0 (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1272">https://github.com/Farama-Foundation/PettingZoo/pull/1272</a>).</li>
<li>AgileRL tutorials updated for version 2.0.0 (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1258">https://github.com/Farama-Foundation/PettingZoo/pull/1258</a>).</li>
</ul>
<h2>New features and improvements</h2>
<ul>
<li>Unused ansi rendering code was removed from tictactoe (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1171">https://github.com/Farama-Foundation/PettingZoo/pull/1171</a>).</li>
<li>Compatibility with pytest version 8 was added (<a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="2123470340" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1177" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1177/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1177">#1177</a>).</li>
<li>Unneeded warning  in Maze Craze was removed (<a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="2094073272" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1164" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1164/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1164">#1164</a>).</li>
<li>Comments about necessary linux packages were added in README (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1191">https://github.com/Farama-Foundation/PettingZoo/pull/1191</a>).</li>
<li>Update to third_party_envs.md (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1201">https://github.com/Farama-Foundation/PettingZoo/pull/1201</a>).</li>
<li>Update the TicTacToe environment (<a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="2196588921" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1192" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1192/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1192">#1192</a>).</li>
<li>Added radius rescaling to MPE simple env (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1213">https://github.com/Farama-Foundation/PettingZoo/pull/1213</a>).</li>
<li>Add an easy-to-install gfootball environment, SMAC and SMACv2 with pettingzoo apis in <code>third_party_envs</code> (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1217">https://github.com/Farama-Foundation/PettingZoo/pull/1217</a>).</li>
<li>Box Jump added to third party environments (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1276">https://github.com/Farama-Foundation/PettingZoo/pull/1276</a>).</li>
<li>Support for python 3.12 enabled (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1226">https://github.com/Farama-Foundation/PettingZoo/pull/1226</a>).</li>
<li>Duplicate code in RLCard environments removed (<a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="2991363981" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1282" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1282/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1282">#1282</a>).</li>
<li>Deprecation warnings added to MPE imports (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1280">https://github.com/Farama-Foundation/PettingZoo/pull/1280</a>).</li>
</ul>
<h2>Bug fixes</h2>
<ul>
<li>30,000-ish warnings from pytest fixed (<a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="2092293272" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1157" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1157/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1157">#1157</a>).</li>
<li>Pyright upgrade fixed (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1166">https://github.com/Farama-Foundation/PettingZoo/pull/1166</a>).</li>
<li>Typo fix in parallel API link in <code>custom_environment.index.md</code> (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1183">https://github.com/Farama-Foundation/PettingZoo/pull/1183</a>).</li>
<li>MacOS pygame <code>no hardware accelerated device</code> error fixed (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1190">https://github.com/Farama-Foundation/PettingZoo/pull/1190</a>).</li>
<li>Test to handle nested observation dicts fixed (<a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="2100832080" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1172" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1172/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1172">#1172</a>).</li>
<li>Images that weren't rendering correctly with inline LaTeX fixed (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1198">https://github.com/Farama-Foundation/PettingZoo/pull/1198</a>).</li>
<li>Bug in SB3 tutorial ActionMask fixed (<a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="2277952539" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1203" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1203/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1203">#1203</a>).</li>
<li>TerminateIllegalWrapper bug fix (<a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="2283755952" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1206" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1206/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1206">#1206</a>).</li>
<li>Order enforcing wrapper bug fix (<a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="2281666682" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1205" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1205/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1205">#1205</a>).</li>
<li>Fixed error in render function for CustomActionMaskedEnvironment Class (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1239">https://github.com/Farama-Foundation/PettingZoo/pull/1239</a>).</li>
<li>Broken tests for connect_four fixed (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1243">https://github.com/Farama-Foundation/PettingZoo/pull/1243</a>).</li>
<li>Github Workflow for Building Documentations fixed (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1268">https://github.com/Farama-Foundation/PettingZoo/pull/1268</a>).</li>
<li>Pyright type error fixed (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1270">https://github.com/Farama-Foundation/PettingZoo/pull/1270</a>).</li>
<li>AgileRL tutorial CI/CD workflow fixed (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1275">https://github.com/Farama-Foundation/PettingZoo/pull/1275</a>).</li>
<li>AECEnv/ParallelEnv rps examples made deterministic by fixing the setting of the RNG seed (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1277">https://github.com/Farama-Foundation/PettingZoo/pull/1277</a>).</li>
<li>Items used in the library were not explicitly exported and now are (<a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="2991398792" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1283" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1283/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1283">#1283</a>).</li>
<li>build-publish workflow fixed (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1293">https://github.com/Farama-Foundation/PettingZoo/pull/1293</a>).</li>
</ul>
<h2>Documentation updates</h2>
<ul>
<li>Observation type in parallel_rps doc example was corrected (<a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="2100741393" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1170" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1170/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1170">#1170</a>).</li>
<li>Observation space documentation in simple_adversary.py was corrected (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1189">https://github.com/Farama-Foundation/PettingZoo/pull/1189</a>).</li>
<li>Documentation of the observation format in Simple World Comm was updated (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1212">https://github.com/Farama-Foundation/PettingZoo/pull/1212</a>).</li>
<li>Dead link fixed in Tianshou tutorial (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1214">https://github.com/Farama-Foundation/PettingZoo/pull/1214</a>).</li>
<li>Swapped colors in waterworld description fixed (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1210">https://github.com/Farama-Foundation/PettingZoo/pull/1210</a>).</li>
<li>Removing an erroneous paragraph in "About AEC" (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1247">https://github.com/Farama-Foundation/PettingZoo/pull/1247</a>).</li>
<li>Update PistonBall documentation (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1245">https://github.com/Farama-Foundation/PettingZoo/pull/1245</a>).</li>
<li>Fix Documentation to properly match/display the correct environment for Pong (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1257">https://github.com/Farama-Foundation/PettingZoo/pull/1257</a>).</li>
<li>AgileRL tutorials documentation updated for version 2.0.0 (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1258">https://github.com/Farama-Foundation/PettingZoo/pull/1258</a>).</li>
<li>Deprecation warnings added to MPE documentation (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1280">https://github.com/Farama-Foundation/PettingZoo/pull/1280</a>).</li>
</ul>
<h2>New Contributors</h2>
<ul>
<li><a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/dm-ackerman/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/dm-ackerman">@dm-ackerman</a> made their first contribution in <a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="2092293272" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1157" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1157/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1157">#1157</a></li>
<li><a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/mikepratt1/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/mikepratt1">@mikepratt1</a> made their first contribution in <a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="2208046540" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1196" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1196/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1196">#1196</a></li>
<li><a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/JorasOliveira/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/JorasOliveira">@JorasOliveira</a> made their first contribution in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/1201">https://github.com/Farama-Foundation/PettingZoo/pull/1201</a></li>
<li><a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/pandyah5/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/pandyah5">@pandyah5</a> made their first contribution in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/1212">https://github.com/Farama-Foundation/PettingZoo/pull/1212</a></li>
<li><a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/ajmeek/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/ajmeek">@ajmeek</a> made their first contribution in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/1214">https://github.com/Farama-Foundation/PettingZoo/pull/1214</a></li>
<li><a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/Zoraiyo/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/Zoraiyo">@Zoraiyo</a> made their first contribution in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/1210">https://github.com/Farama-Foundation/PettingZoo/pull/1210</a></li>
<li><a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/xihuai18/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/xihuai18">@xihuai18</a> made their first contribution in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/1217">https://github.com/Farama-Foundation/PettingZoo/pull/1217</a></li>
<li><a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/florin-pop/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/florin-pop">@florin-pop</a> made their first contribution in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/1218">https://github.com/Farama-Foundation/PettingZoo/pull/1218</a></li>
<li><a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/mariojerez/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/mariojerez">@mariojerez</a> made their first contribution in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/1239">https://github.com/Farama-Foundation/PettingZoo/pull/1239</a></li>
<li><a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/MatthewSbar/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/MatthewSbar">@MatthewSbar</a> made their first contribution in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/1234">https://github.com/Farama-Foundation/PettingZoo/pull/1234</a></li>
<li><a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/Tanmay692004/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/Tanmay692004">@Tanmay692004</a> made their first contribution in <a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="2768208492" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1256" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1256/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1256">#1256</a></li>
<li><a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/ema-pe/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/ema-pe">@ema-pe</a> made their first contribution in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/1247">https://github.com/Farama-Foundation/PettingZoo/pull/1247</a></li>
<li><a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/yjhan96/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/yjhan96">@yjhan96</a> made their first contribution in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/1263">https://github.com/Farama-Foundation/PettingZoo/pull/1263</a></li>
<li><a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/anordin95/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/anordin95">@anordin95</a> made their first contribution in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/1245">https://github.com/Farama-Foundation/PettingZoo/pull/1245</a></li>
<li><a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/kuds/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/kuds">@kuds</a> made their first contribution in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/1257">https://github.com/Farama-Foundation/PettingZoo/pull/1257</a></li>
<li><a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/zzbuzzard/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/zzbuzzard">@zzbuzzard</a> made their first contribution in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/1276">https://github.com/Farama-Foundation/PettingZoo/pull/1276</a></li>
</ul>
<p><strong>Full Changelog</strong>: <a class="commit-link" href="https://github.com/Farama-Foundation/PettingZoo/compare/1.24.3...1.25.0"><tt>1.24.3...1.25.0</tt></a></p>

## PettingZoo 1.24.3

*Released on 2024-01-18 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.24.3) - [PyPI](https://pypi.org/project/pettingzoo/1.24.3/)*

<h2>PettingZoo 1.24.3 Release Notes:</h2>
<p>This is a minor release with some minor bugfixes, improvements, documentation updates. Most notably, we have added a <code>state</code> function to the multiwalker env, and fixed a bug causing wrappers to clear custom attributes from underlying environments, see <a href="https://github.com/Farama-Foundation/PettingZoo/pull/1140">https://github.com/Farama-Foundation/PettingZoo/pull/1140</a> for more information.</p>
<p>We have also added a dictionary, mapping from env name to env modules for each environment type, accessible as follows: <code>from pettingzoo.mpe import mpe_environments</code>. These mapping are combined to make a list of all environments: <code>from pettingzoo.utils.all_modules import all_environments</code>, both mappings containing keys such as <code>mpe/simple_adversary_v3</code>. For more information, see <a href="https://github.com/Farama-Foundation/PettingZoo/pull/1155">https://github.com/Farama-Foundation/PettingZoo/pull/1155</a></p>
<h2>New Features and Improvements</h2>
<ul>
<li>feature/provide access to wrapped attr (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1140">https://github.com/Farama-Foundation/PettingZoo/pull/1140</a>)</li>
<li>Adding state function to multiwalker (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1149">https://github.com/Farama-Foundation/PettingZoo/pull/1149</a>)</li>
<li>Add mappings from env name to env module (e.g., <code>mpe_environments</code>) in addition to <code>all_environments</code> (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1155">https://github.com/Farama-Foundation/PettingZoo/pull/1155</a>)</li>
</ul>
<h2>Bug Fixes</h2>
<ul>
<li>Fix ray requirements for tutorial (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1139">https://github.com/Farama-Foundation/PettingZoo/pull/1139</a>)</li>
<li>Fix MPE SimpleEnv continuous actions to move in the same direction as discrete case (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1144">https://github.com/Farama-Foundation/PettingZoo/pull/1144</a>)</li>
</ul>
<h2>Documentation Updates</h2>
<ul>
<li>Add MATS Gym to 3rd party env list (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1152">https://github.com/Farama-Foundation/PettingZoo/pull/1152</a>)</li>
<li>Fix the comments for check_for_winner (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1148">https://github.com/Farama-Foundation/PettingZoo/pull/1148</a>)</li>
<li>Include AgileRL tutorials in tutorials list in README.md (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1137">https://github.com/Farama-Foundation/PettingZoo/pull/1137</a>)</li>
<li>Added single quotes around pip install arguments with square brackets (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1153">https://github.com/Farama-Foundation/PettingZoo/pull/1153</a>)</li>
<li>Add single quotes around all pip install extras (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1154">https://github.com/Farama-Foundation/PettingZoo/pull/1154</a>)</li>
</ul>
<h2>Contributors</h2>
<p>This release includes contributions from: <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/elliottower/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/elliottower">@elliottower</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/ffelten/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/ffelten">@ffelten</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/axelbr/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/axelbr">@axelbr</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/shahofblah/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/shahofblah">@shahofblah</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/helpingstar/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/helpingstar">@helpingstar</a> and <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/nicku-a/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/nicku-a">@nicku-a</a></p>
<p>Many thanks to our contributors, as well as many past contributors who have made this possible. We would also like to thank everyone who has helped out with bug reports or feature suggestions, which are critical to our development. We are always welcoming new contributors, if you are interested please join our Discord server at <a href="https://discord.gg/nhvKkYa6qX" rel="nofollow">https://discord.gg/nhvKkYa6qX</a></p>
<p><strong>Full Changelog</strong>: <a class="commit-link" href="https://github.com/Farama-Foundation/PettingZoo/compare/1.24.2...1.24.3"><tt>1.24.2...1.24.3</tt></a></p>

## PettingZoo 1.24.2

*Released on 2023-11-16 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.24.2) - [PyPI](https://pypi.org/project/pettingzoo/1.24.2/)*

<h2>PettingZoo 1.24.2 Release Notes:</h2>
<p>This release includes three new tutorials from <a href="https://github.com/AgileRL/AgileRL">AgileRL</a>, as well as a number of bugfixes, testing improvements, and documentation updates.</p>
<h2>New Features and Improvements</h2>
<ul>
<li>AgileRL tutorials: <a href="https://pettingzoo.farama.org/main/tutorials/agilerl/MATD3/" rel="nofollow">MATD3</a>, <a href="https://pettingzoo.farama.org/main/tutorials/agilerl/MADDPG/" rel="nofollow">MADDPG</a>, and <a href="https://pettingzoo.farama.org/main/tutorials/agilerl/DQN/" rel="nofollow">DQN</a> self-play/curriculum learning (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1086">https://github.com/Farama-Foundation/PettingZoo/pull/1086</a>, <a href="https://github.com/Farama-Foundation/PettingZoo/pull/1124">https://github.com/Farama-Foundation/PettingZoo/pull/1124</a>, <a href="https://github.com/Farama-Foundation/PettingZoo/pull/1128">https://github.com/Farama-Foundation/PettingZoo/pull/1128</a>)
<ul>
<li>These are now our most highly performant and actively maintained tutorials, visit the <a href="https://discord.gg/eB8HyTA2ux" rel="nofollow">AgileRL discord</a> questions/troubleshooting</li>
</ul>
</li>
<li>Add multi-episode wrapper for AEC and parallel envs (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1105">https://github.com/Farama-Foundation/PettingZoo/pull/1105</a>)
<ul>
<li>This can be used for example, for evaluating the results of multiple rounds of Texas Hold'em Poker, rather than a single hand</li>
</ul>
</li>
</ul>
<h2>Bug Fixes</h2>
<ul>
<li>Check <code>parallel_seed_test</code> for all envs, fix <code>seed_test</code> to actually use <code>num_cycles</code> arg (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1088">https://github.com/Farama-Foundation/PettingZoo/pull/1088</a>)</li>
<li>Fix hanabi not rendering on <code>env.step()</code>, clean up code (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1087">https://github.com/Farama-Foundation/PettingZoo/pull/1087</a>)</li>
<li>Clean up parallel_api_test (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1095">https://github.com/Farama-Foundation/PettingZoo/pull/1095</a>)</li>
<li>Update CONTRIBUTING.md to include testing requirements (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1097">https://github.com/Farama-Foundation/PettingZoo/pull/1097</a>)</li>
<li>Update parallel_test.py to support Ray RLLib MultiAgentEnv (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1096">https://github.com/Farama-Foundation/PettingZoo/pull/1096</a>)</li>
<li>Bugfixes for RLCard environments: render fps, black screen flashing (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1103">https://github.com/Farama-Foundation/PettingZoo/pull/1103</a>)</li>
<li>Allow parallel envs to have other optional keys in info/obs dicts (e.g., "common") (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1110">https://github.com/Farama-Foundation/PettingZoo/pull/1110</a>)</li>
<li>Dead variable removal + macOS pygame fix (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1107">https://github.com/Farama-Foundation/PettingZoo/pull/1107</a>)</li>
<li>Update Ray tutorials to RLlib 2.7.0 by (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1112">https://github.com/Farama-Foundation/PettingZoo/pull/1112</a>)</li>
<li>Change AEC <code>last()</code> to assert <code>agent is not None</code>, accounting for non-string <code>AgentID</code>'s (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1120">https://github.com/Farama-Foundation/PettingZoo/pull/1120</a>)</li>
<li>Fix typo simple_reference docstring, fix workflows to use python 3.11 by default (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1128">https://github.com/Farama-Foundation/PettingZoo/pull/1128</a>)</li>
<li>Fix minor bug in TerminateIllegal wrapper indexing empty info dict (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1129">https://github.com/Farama-Foundation/PettingZoo/pull/1129</a>)</li>
<li>Fix a rendering bug of MPE environment by (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1130">https://github.com/Farama-Foundation/PettingZoo/pull/1130</a>)</li>
<li>Fix agent indexing bug in SB3 tutorials (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1133">https://github.com/Farama-Foundation/PettingZoo/pull/1133</a>)</li>
<li>Fix seed test to work with action_mask in info, add tests to ensure info action masking works (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1134">https://github.com/Farama-Foundation/PettingZoo/pull/1134</a>)</li>
<li>Fix bug with generated_agents custom AgentID tests (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1135">https://github.com/Farama-Foundation/PettingZoo/pull/1135</a>)</li>
</ul>
<h2>Documentation Updates</h2>
<ul>
<li>Update documentation testing (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1089">https://github.com/Farama-Foundation/PettingZoo/pull/1089</a>, <a href="https://github.com/Farama-Foundation/PettingZoo/pull/1090">https://github.com/Farama-Foundation/PettingZoo/pull/1090</a>)</li>
<li>Fix broken documentation links (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1092">https://github.com/Farama-Foundation/PettingZoo/pull/1092</a>)</li>
<li>Fix typo in environment creation docs (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1116">https://github.com/Farama-Foundation/PettingZoo/pull/1116</a>)</li>
</ul>
<h2>Contributors</h2>
<p>This release includes contributions from: <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/elliottower/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/elliottower">@elliottower</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/nicku-a/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/nicku-a">@nicku-a</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/mikepratt1/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/mikepratt1">@mikepratt1</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/xixinzhang/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/xixinzhang">@xixinzhang</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/umutucak/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/umutucak">@umutucak</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/jjshoots/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/jjshoots">@jjshoots</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/chrisyeh96/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/chrisyeh96">@chrisyeh96</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/Fernadoo/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/Fernadoo">@Fernadoo</a>, and <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/Kchour/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/Kchour">@Kchour</a></p>
<p>Many thanks to our contributors, as well as many past contributors who have made this possible. We would also like to thank everyone who has helped out with bug reports or feature suggestions, which are critical to our development. We are always welcoming new contributors, if you are interested please join our Discord server at <a href="https://discord.gg/nhvKkYa6qX" rel="nofollow">https://discord.gg/nhvKkYa6qX</a></p>
<p><strong>Full Changelog</strong>: <a class="commit-link" href="https://github.com/Farama-Foundation/PettingZoo/compare/1.24.1...1.24.2"><tt>1.24.1...1.24.2</tt></a></p>

## PettingZoo 1.24.1

*Released on 2023-09-04 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.24.1) - [PyPI](https://pypi.org/project/pettingzoo/1.24.1/)*

<h2>PettingZoo 1.24.1 Release Notes:</h2>
<p>This is a hotfix release to fix compatibility issues with <a href="https://github.com/Farama-Foundation/Shimmy">Shimmy</a>, due to an unintentional typevar deletion.</p>
<p>Other changes include: minor fixes to the <code>knights_archers_zombies</code> environment, improved CI testing (including using <a href="https://github.com/pytest-dev/pytest-xdist">pytest-xdist</a> to utilize parallelization), and new documentation testing using <a href="https://github.com/modal-labs/pytest-markdown-docs">pytest-markdown-docs</a>, ensuring that every codeblock in our documentation runs successfully--including environment usage scripts.</p>
<p>Environment creation documentation has also improved and made more beginner-friendly. The <code>Environment Creation Tutorial</code> has also been renamed to <code>Custom Environment Tutorial</code>, to avoid confusion with the Getting Started section's <code>Environment Creation</code> page.</p>
<h2>Bug Fixes</h2>
<ul>
<li>Add back ObsDict and ActionDict to env.py (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1077">https://github.com/Farama-Foundation/PettingZoo/pull/1077</a>)
<ul>
<li>These definitions were mistakenly removed in the previous release, apologies for the inconveniences</li>
</ul>
</li>
<li>Fix rendering FPS and manual control script for knights_archers_zombies (<a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="1870131901" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1080" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1080/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1080">#1080</a>)</li>
<li>Clean up duplicated python tests, add additional parameter combination tests (<a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="1863482709" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1074" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1074/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1074">#1074</a>)</li>
</ul>
<h2>Documentation Updates</h2>
<ul>
<li>Add doctesting for all codeblocks in documentation, including usage scripts (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1083">https://github.com/Farama-Foundation/PettingZoo/pull/1083</a>)</li>
<li>Update environment creation tutorials (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1082">https://github.com/Farama-Foundation/PettingZoo/pull/1082</a>, <a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="1879045929" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/1084" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/1084/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/1084">#1084</a>)</li>
</ul>
<p><strong>Full Changelog</strong>: <a class="commit-link" href="https://github.com/Farama-Foundation/PettingZoo/compare/1.24.0...1.24.1"><tt>1.24.0...1.24.1</tt></a></p>

## PettingZoo 1.24.0

*Released on 2023-08-22 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.24.0) - [PyPI](https://pypi.org/project/pettingzoo/1.24.0/)*

<h2>PettingZoo 1.24.0 Release Notes:</h2>
<p>This release includes support for Python 3.11, many updates to <a href="https://pettingzoo.farama.org/environments/classic/" rel="nofollow">Classic</a> environments (including updated Chess and Hanabi environment versions, and rendering for all RLCard envs), and many bugfixes, testing expansion, documentation updates.</p>
<p>We are also excited to announce 3 tutorials for <a href="https://github.com/DLR-RM/stable-baselines3">Stable-Baselines3</a>, updated RLlib tutorials (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1051">https://github.com/Farama-Foundation/PettingZoo/pull/1051</a>), and an updated <a href="https://github.com/vwxyzjn/cleanrl">CleanRL</a> multi-agent Atari tutorial including <a href="https://wandb.ai/" rel="nofollow">WandB</a> and <a href="https://www.tensorflow.org/tensorboard" rel="nofollow">TensorBoard</a> integration.</p>
<p>Co-released in order to make this release possible are <a href="https://github.com/Farama-Foundation/SuperSuit/releases/tag/3.9.0">SuperSuit 3.9.0</a> and <a href="https://github.com/Farama-Foundation/Shimmy/releases/tag/v1.2.0">Shimmy 1.2.0</a>, fixing <a href="https://github.com/DLR-RM/stable-baselines3">Stable-Baselines3</a> and <a href="https://github.com/deepmind/open_spiel">OpenSpiel</a> compatibility, respectively.</p>
<h2>Breaking Changes</h2>
<ul>
<li>Python 3.7 is no longer supported, as it has reached end-of-life (<a href="https://endoflife.date/python" rel="nofollow">link</a>)</li>
<li>We have deprecated <code>chess_v5</code> in favor of updated <code>chess_v6</code></li>
<li>We have deprecated <code>hanabi_v4</code> in favor of <code>hanabi_v5</code></li>
</ul>
<h2>New Features and Improvements</h2>
<ul>
<li>Python 3.11 support (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1029">https://github.com/Farama-Foundation/PettingZoo/pull/1029</a>)</li>
<li>Permit AgentIDs other than <code>str</code> (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1071">https://github.com/Farama-Foundation/PettingZoo/pull/1071</a>)
<ul>
<li>It is now acceptable to use other types such as integers as AgentIDs</li>
</ul>
</li>
<li>Add <a href="https://github.com/DLR-RM/stable-baselines3">Stable-Baselines3</a> tutorial (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1015">https://github.com/Farama-Foundation/PettingZoo/pull/1015</a>, <a href="https://github.com/Farama-Foundation/PettingZoo/pull/1017">https://github.com/Farama-Foundation/PettingZoo/pull/1017</a>), with examples for:
<ul>
<li>Vectorized environments with visual observations (<a href="https://pettingzoo.farama.org/tutorials/sb3/kaz/" rel="nofollow">Knights, Archers, Zombies</a>)</li>
<li>Vectorized environments with non-visual observations (<a href="https://pettingzoo.farama.org/tutorials/sb3/waterworld/" rel="nofollow">Waterworld</a>)</li>
<li>Environments with illegal action masking observations (<a href="https://pettingzoo.farama.org/main/tutorials/sb3/connect_four/" rel="nofollow">Connect Four</a>)</li>
</ul>
</li>
<li>Add updated <a href="https://github.com/vwxyzjn/cleanrl">CleanRL</a> multi-agent <a href="https://pettingzoo.farama.org/environments/atari/" rel="nofollow">Atari</a> example (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1033">https://github.com/Farama-Foundation/PettingZoo/pull/1033</a>)
<ul>
<li>Adapted to work with Gymnasium and current PettingZoo/SuperSuit</li>
<li>Full training script with CLI/logging and integration with <a href="https://wandb.ai/" rel="nofollow">WandB</a> and <a href="https://www.tensorflow.org/tensorboard" rel="nofollow">TensorBoard</a></li>
</ul>
</li>
<li>Update <a href="https://pettingzoo.farama.org/environments/classic/chess/" rel="nofollow">Chess</a> to v6:
<ul>
<li>Add checks for insufficient material, 50-moves and 3-fold repetition (<a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="1749724753" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/997" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/997/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/997">#997</a>)</li>
<li>Fix to white perspective, fix observation bug, add documentation (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1004">https://github.com/Farama-Foundation/PettingZoo/pull/1004</a>)</li>
<li>En passant represenation (see <a href="https://github.com/Farama-Foundation/PettingZoo/blob/6a0498956fbd0de6b942e520ac1130e7ed6ef855/pettingzoo/classic/chess/chess_utils.py#L311">docstring</a>) has been made consistent with Leela Chess Zero (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1004">https://github.com/Farama-Foundation/PettingZoo/pull/1004</a>)</li>
<li>Update python-chess version from 1.7.0 to 1.9.4 (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1026">https://github.com/Farama-Foundation/PettingZoo/pull/1026</a>)</li>
</ul>
</li>
<li>Update <a href="https://pettingzoo.farama.org/environments/classic/hanabi/" rel="nofollow">Hanabi</a> to v5:
<ul>
<li>Now depends on <a href="https://shimmy.farama.org/" rel="nofollow">Shimmy</a>'s <a href="https://shimmy.farama.org/environments/open_spiel/" rel="nofollow">OpenSpielCompatibility</a> wrapper (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/948">https://github.com/Farama-Foundation/PettingZoo/pull/948</a>)</li>
<li>OpenSpiel is better tested, superior performance due to C++ implementation, and removes dependency on unmaintained <a href="https://github.com/deepmind/hanabi-learning-environment">Hanabi Learning Environment</a></li>
<li>First update in over 2 years, fixed a large number of issues and brought up to current code standards</li>
</ul>
</li>
<li>Add rendering for <a href="https://pettingzoo.farama.org/environments/classic/gin_rummy/" rel="nofollow">Gin Rummy</a>, <a href="https://pettingzoo.farama.org/environments/classic/leduc_holdem/" rel="nofollow">Leduc Holdem</a>, and <a href="https://pettingzoo.farama.org/environments/classic/tictactoe/" rel="nofollow">Tic-Tac-Toe</a> (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1054">https://github.com/Farama-Foundation/PettingZoo/pull/1054</a>)</li>
<li>Adapt <a href="https://pettingzoo.farama.org/api/wrappers/pz_wrappers/#pettingzoo.utils.wrappers.AssertOutOfBoundsWrapper" rel="nofollow">AssertOutOfBounds</a> wrapper to work with all environments, rather than discrete only (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1046">https://github.com/Farama-Foundation/PettingZoo/pull/1046</a>)</li>
<li>Add additional pre-commit hooks, doctests to match Gymnasium (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1012">https://github.com/Farama-Foundation/PettingZoo/pull/1012</a>)</li>
</ul>
<h2>Bug Fixes</h2>
<ul>
<li>Fix <a href="https://pettingzoo.farama.org/environments/butterfly/pistonball" rel="nofollow">Pistonball</a> to only render if render_mode is not None (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1014">https://github.com/Farama-Foundation/PettingZoo/pull/1014</a>)</li>
<li>Fix <a href="https://pettingzoo.farama.org/environments/classic/connect_four/" rel="nofollow">Connect Four</a> not switching to next agent after termination (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1020">https://github.com/Farama-Foundation/PettingZoo/pull/1020</a>)</li>
<li>Fix classic environments screen sizes, add type hints, fix pre-commit (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/998">https://github.com/Farama-Foundation/PettingZoo/pull/998</a>)</li>
<li>Fix all environments to render at correct FPS, clean up pygame code (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/999">https://github.com/Farama-Foundation/PettingZoo/pull/999</a>)</li>
<li>Fix SuperSuit integration for <a href="https://pettingzoo.farama.org/tutorials/sb3/" rel="nofollow">SB3 tutorials</a> (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1031">https://github.com/Farama-Foundation/PettingZoo/pull/1031</a>)</li>
<li>Update <a href="https://pettingzoo.farama.org/tutorials/cleanrl/" rel="nofollow">CleanRL tutorial</a> requirements to most recent SuperSuit/PettingZoo versions (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1019">https://github.com/Farama-Foundation/PettingZoo/pull/1019</a>)</li>
<li>Update <a href="https://pettingzoo.farama.org/tutorials/rllib/" rel="nofollow">RLlib tutorial</a> requirements to most recent SuperSuit/PettingZoo versions by (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1018">https://github.com/Farama-Foundation/PettingZoo/pull/1018</a>)</li>
<li>Fix typo in Waterworld documentation (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1058">https://github.com/Farama-Foundation/PettingZoo/pull/1058</a>)</li>
</ul>
<h2>Documentation Updates</h2>
<ul>
<li>Add working usage examples for every environment automatically (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1057">https://github.com/Farama-Foundation/PettingZoo/pull/1057</a>)</li>
<li>Significantly expand <a href="https://pettingzoo.farama.org/api/aec/" rel="nofollow">AEC</a> and <a href="https://pettingzoo.farama.org/api/parallel/#" rel="nofollow">Parallel API</a> documentation with comparisons to EFGs/POSGs (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1041">https://github.com/Farama-Foundation/PettingZoo/pull/1041</a>, <a href="https://github.com/Farama-Foundation/PettingZoo/pull/1055">https://github.com/Farama-Foundation/PettingZoo/pull/1055</a>)</li>
<li>Enable doctesting to ensure docstring code examples are correct (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1016">https://github.com/Farama-Foundation/PettingZoo/pull/1016</a>)</li>
<li>Update environments demo and environment GIFs (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/993">https://github.com/Farama-Foundation/PettingZoo/pull/993</a>, <a href="https://github.com/Farama-Foundation/PettingZoo/pull/1011">https://github.com/Farama-Foundation/PettingZoo/pull/1011</a>)</li>
<li>Fix typos in <a href="https://pettingzoo.farama.org/tutorials/tianshou/" rel="nofollow">Tianshou tutorial</a> (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/994">https://github.com/Farama-Foundation/PettingZoo/pull/994</a>)</li>
<li>Update and expand <a href="https://pettingzoo.farama.org/environments/classic/chess/" rel="nofollow">Chess</a> documentation (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1002">https://github.com/Farama-Foundation/PettingZoo/pull/1002</a>, <a href="https://github.com/Farama-Foundation/PettingZoo/pull/1003">https://github.com/Farama-Foundation/PettingZoo/pull/1003</a>, <a href="https://github.com/Farama-Foundation/PettingZoo/pull/1013">https://github.com/Farama-Foundation/PettingZoo/pull/1013</a>)</li>
<li>Update documentation site <a href="https://pettingzoo.farama.org/environments/classic/chess/" rel="nofollow">Chess</a> gif to use current version and pixel art instead of ascii (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1010">https://github.com/Farama-Foundation/PettingZoo/pull/1010</a>)</li>
<li>Add pre-commit, code style black badges to README (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1024">https://github.com/Farama-Foundation/PettingZoo/pull/1024</a>)</li>
<li>Add third party environment: <a href="https://pettingzoo.farama.org/main/environments/third_party_envs/#interactive-connect-four" rel="nofollow">Interactive Connect Four</a> using HuggingFace Spaces (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1034">https://github.com/Farama-Foundation/PettingZoo/pull/1034</a>)</li>
<li>Fix typos in parallel env documentation (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1047">https://github.com/Farama-Foundation/PettingZoo/pull/1047</a>, <a href="https://github.com/Farama-Foundation/PettingZoo/pull/1045">https://github.com/Farama-Foundation/PettingZoo/pull/1045</a>)</li>
<li>Fix typos in environment creation tutorial (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/1036">https://github.com/Farama-Foundation/PettingZoo/pull/1036</a>, <a href="https://github.com/Farama-Foundation/PettingZoo/pull/1037">https://github.com/Farama-Foundation/PettingZoo/pull/1037</a>, <a href="https://github.com/Farama-Foundation/PettingZoo/pull/1038">https://github.com/Farama-Foundation/PettingZoo/pull/1038</a>)</li>
</ul>
<h2>Contributors</h2>
<p>This release includes contributions from: <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/elliottower/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/elliottower">@elliottower</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/DmytroIvasiuk/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/DmytroIvasiuk">@DmytroIvasiuk</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/jacob975/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/jacob975">@jacob975</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/dylwil3/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/dylwil3">@dylwil3</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/Jammf/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/Jammf">@Jammf</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/Bamboofungus/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/Bamboofungus">@Bamboofungus</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/BertrandDecoster/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/BertrandDecoster">@BertrandDecoster</a>, <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/murtazarang/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/murtazarang">@murtazarang</a> and <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/pimpale/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/pimpale">@pimpale</a>.</p>
<p>Many thanks to our contributors, as well as many past contributors who have made this possible. We would also like to thank everyone who has helped out with bug reports or feature suggestions, which are critical to our development. We are always welcoming new contributors, if you are interested please join our Discord server at <a href="https://discord.gg/nhvKkYa6qX" rel="nofollow">https://discord.gg/nhvKkYa6qX</a></p>
<p><strong>Full Changelog</strong>: <a class="commit-link" href="https://github.com/Farama-Foundation/PettingZoo/compare/1.23.1...1.24.0"><tt>1.23.1...1.24.0</tt></a></p>

## PettingZoo 1.23.1

*Released on 2023-05-24 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.23.1) - [PyPI](https://pypi.org/project/pettingzoo/1.23.1/)*

<h2><strong>PettingZoo 1.23.1 Release Notes:</strong></h2>
<p>This release is a small hotfix to fix compatibility issues with <a href="https://github.com/Farama-Foundation/shimmy">Shimmy</a> and other small bugs.</p>
<h3><strong>Bug Fixes:</strong></h3>
<ul>
<li>Fix bug in API test <code>test_action_flexibility()</code> (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/986">https://github.com/Farama-Foundation/PettingZoo/pull/986</a>)
<ul>
<li>Fixes tests for Shimmy's OpenSpiel wrapper</li>
</ul>
</li>
<li>Remove <code>ParrellEnv.seed()</code> (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/987">https://github.com/Farama-Foundation/PettingZoo/pull/987</a>)</li>
<li>Update RLlib requirements (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/992">https://github.com/Farama-Foundation/PettingZoo/pull/992</a>)
<ul>
<li>Note: RLlib's PettingZoo wrapper is currently broken, but will be fixed with <a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="1679764610" data-permission-text="Title is private" data-url="https://github.com/ray-project/ray/issues/34696" data-hovercard-type="pull_request" data-hovercard-url="/ray-project/ray/pull/34696/hovercard" href="https://github.com/ray-project/ray/pull/34696">ray-project/ray#34696</a> and <a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="1608885798" data-permission-text="Title is private" data-url="https://github.com/ray-project/ray/issues/32999" data-hovercard-type="pull_request" data-hovercard-url="/ray-project/ray/pull/32999/hovercard" href="https://github.com/ray-project/ray/pull/32999">ray-project/ray#32999</a></li>
</ul>
</li>
</ul>
<h3><strong>Documentation Updates:</strong></h3>
<ul>
<li>Add info about aec and parallel APIs to homepage (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/985">https://github.com/Farama-Foundation/PettingZoo/pull/985</a>)</li>
<li>Create CITATION.cff (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/990">https://github.com/Farama-Foundation/PettingZoo/pull/990</a>)</li>
<li>Added Carla gym to third_party_envs.md (<a href="https://github.com/Farama-Foundation/PettingZoo/pull/991">https://github.com/Farama-Foundation/PettingZoo/pull/991</a>)</li>
</ul>
<p><strong>Full Changelog</strong>: <a class="commit-link" href="https://github.com/Farama-Foundation/PettingZoo/compare/1.23.0...1.23.1"><tt>1.23.0...1.23.1</tt></a></p>

## PettingZoo 1.23.0

*Released on 2023-05-15 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.23.0) - [PyPI](https://pypi.org/project/pettingzoo/1.23.0/)*

<h2><strong>PettingZoo 1.23.0 Release Notes:</strong></h2>
<p>This release finishes the process of standardizing the PettingZoo API to fully match <a href="https://github.com/Farama-Foundation/Gymnasium">Gymnasium</a>. The deprecated <code>env.seed()</code> method has been removed in favor of <code>env.reset(seed=seed)</code>, and the <code>return_info</code> argument from <code>reset()</code> has been removed—info is now always returned on reset.</p>
<p>New features include full support for serialization using <a href="https://docs.python.org/3/library/pickle.html" rel="nofollow">Pickle</a>, and updated testing: <a href="https://github.com/Farama-Foundation/PettingZoo/pull/928">pickle tests</a>, <a href="https://github.com/Farama-Foundation/PettingZoo/pull/946">improved API test</a>, and <a href="https://github.com/Farama-Foundation/PettingZoo/pull/946">re-written seed test</a> (matching Gymnasium). The library has also been updated to use <code>pyproject.toml</code>, to make installation more consistent and reliable, and to comply with<a href="https://peps.python.org/pep-0621/" rel="nofollow"> PEP 621</a> standards.</p>
<p>This release includes significant documentation updates: full installation and usage examples for each environment type (<a href="https://pettingzoo.farama.org/environments/atari/#installation" rel="nofollow">Atari</a>,<a href="https://pettingzoo.farama.org/environments/butterfly/#installation" rel="nofollow"> Butterfly</a>,<a href="https://pettingzoo.farama.org/environments/classic/#installation" rel="nofollow"> Classic</a>,<a href="https://pettingzoo.farama.org/environments/mpe/#installation" rel="nofollow"> MPE</a>,<a href="https://pettingzoo.farama.org/environments/sisl/#installation" rel="nofollow"> SISL</a>), 9+ new<a href="https://pettingzoo.farama.org/environments/third_party_envs/" rel="nofollow"> third-party-environments</a>, new <a href="https://pettingzoo.farama.org/api/aec/#action-masking" rel="nofollow">action masking documentation</a>, new <a href="https://pettingzoo.farama.org/tutorials/langchain/" rel="nofollow">LangChain tutorial</a>, updated <a href="https://pettingzoo.farama.org/tutorials/cleanrl/" rel="nofollow">CleanRL</a>, <a href="https://pettingzoo.farama.org/tutorials/tianshou/" rel="nofollow">Tianshou</a>, and <a href="https://pettingzoo.farama.org/tutorials/rllib/" rel="nofollow">RLlib</a> tutorials, and more.</p>
<h3><strong>Breaking Changes:</strong></h3>
<p>To ensure full consistency between the PettingZoo and Gymnasium API’s, the following changes have been made:</p>
<p>The deprecated environment <code>seed()</code> method has been fully removed.</p>
<ul>
<li>To seed an environment, call <code>env.reset(seed=0)</code></li>
</ul>
<p>The  <code>return_info</code> argument has been removed from the <code>reset()</code> function.</p>
<ul>
<li>Calls to<code>reset()</code> will now always return <code>observation</code> and <code>info</code>.</li>
</ul>
<h3><strong>New Features and Improvements</strong></h3>
<ul>
<li>Action masking is now supported using either <code>observation[action_mask]</code> or <code>info[action_mask]</code>, with documentation and examples (#953)</li>
<li>Replace setup.py with pyproject.toml (#875)</li>
<li>Remove <code>return_info</code> argument from <code>reset()</code> (#890)</li>
<li>Add type hinting for utils and base environments (#964)</li>
<li>Add <code>aec_wrapper_fn</code> to match <code>parallel_wrapper_fn</code> (#879)</li>
<li>Update SISL<a href="https://pettingzoo.farama.org/environments/sisl/waterworld/" rel="nofollow"> Waterworld</a> environment to increase maximum acceleration, for smoother behavior (#882)</li>
<li>Update MPE simple_spread agent reward (#894), update all MPE envs to update position before velocity, matching the original paper (#970)</li>
</ul>
<h3><strong>Bug Fixes:</strong></h3>
<ul>
<li>Rename <code>BaseParallelWraper</code> to <code>BaseParallelWrapper</code> (fixed typo) (#876, #908)</li>
<li>Removed casting actions to int in parallel_to_aec conversion (#975)</li>
<li>Fix broken Tianshou tutorial and update dependencies (#980)</li>
<li>Fix an issue where MPE envs would render black screen when using the <code>rgb_array</code> mode (#874)</li>
<li>Fix failing CI tests in GitHub workflows (#886)</li>
<li>Fix minor linting issues with pre-commit hooks (#835)</li>
<li>Resolve a large number of pytest warnings (#897)</li>
<li>Remove unnecessary lines in MPE code (#891)</li>
<li>Update Tianshou and CleanRL tutorials to work with the new API changes (#984)</li>
</ul>
<h3><strong>Documentation Updates:</strong></h3>
<ul>
<li>Add full installation and usage examples for each environment type (#906)</li>
<li>Update<a href="https://pettingzoo.farama.org/environments/third_party_envs/" rel="nofollow"> Third-Party Environments</a> with two new custom board game environments (<a href="https://github.com/elliottower/gobblet-rl">gobblet-rl</a> and<a href="https://github.com/elliottower/cathedral-rl"> cathedral-rl</a>) (#907)</li>
<li>Add full documentation for wrappers (including Shimmy compatibility wrappers) (#904, #942)</li>
<li>Add LangChain tutorial (#979)</li>
<li>Updated EnvironmentCreation tutorial (#903, #972)</li>
<li>Updated Tianshou Tutorial (#980)</li>
<li>Update README with getting started information (#950)</li>
<li>Add installation instructions to Getting Started documentation page (#968)</li>
<li>Update docs contributing<a href="https://github.com/Farama-Foundation/PettingZoo/blob/master/docs/README.md"> README</a> (#883)</li>
<li>Update homepage to include video demonstrating environments, cleanup homepage text, add logo (#954, #960)</li>
</ul>
<p><strong>Full Changelog</strong>:<a href="https://github.com/Farama-Foundation/PettingZoo/compare/1.22.3...1.23.0"> 1.22.3...1.23.0</a></p>

## 1.22.4

*Released on 2023-03-20 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.22.4) - [PyPI](https://pypi.org/project/pettingzoo/1.22.4/)*

<h2>This release has been yanked due to breaking API changes. We are working hard to address this in the next release.</h2>
<h2>What's Changed</h2>
<h3>Bug Fixes:</h3>
<ul>
<li>Fix CI issues by <a href="https://github.com/pseudo-rnd-thoughts">@pseudo-rnd-thoughts</a> in<a href="https://github.com/Farama-Foundation/PettingZoo/pull/886"> #886</a></li>
<li>Fix pre-commit hooks <a href="https://github.com/jjshoots">@jjshoots</a> in<a href="https://github.com/Farama-Foundation/PettingZoo/pull/835"> #835</a></li>
<li>Fixing warnings by<a href="https://github.com/reginald-mclean"> @reginald-mclean</a> in<a href="https://github.com/Farama-Foundation/PettingZoo/pull/897"> #897</a></li>
<li>Fix typo: BaseParallelWraper renamed to BaseParallelWrapper by<a href="https://github.com/mikcnt"> @mikcnt</a> in<a href="https://github.com/Farama-Foundation/PettingZoo/pull/876"> #876</a> and<a href="https://github.com/jjshoots"> @jjshoots</a> in<a href="https://github.com/Farama-Foundation/PettingZoo/pull/908"> #908</a></li>
<li>Fixed: black screen rendering for MPE env in rgb_array mode by<a href="https://github.com/cibeah"> @cibeah</a> in<a href="https://github.com/Farama-Foundation/PettingZoo/pull/874"> #874</a></li>
<li>Remove unnecessary lines  in MPE by<a href="https://github.com/sushant1212"> @sushant1212</a> in<a href="https://github.com/Farama-Foundation/PettingZoo/pull/891"> #891</a></li>
<li>New Features and Improvements</li>
<li>Replace setup.py with pyproject.toml by<a href="https://github.com/jjshoots"> @jjshoots</a> in<a href="https://github.com/Farama-Foundation/PettingZoo/pull/875"> #875</a></li>
<li>Remove <code>return_info</code> argument from <code>reset()</code> by<a href="https://github.com/jjshoots"> @jjshoots</a> in<a href="https://github.com/Farama-Foundation/PettingZoo/pull/890"> #890</a></li>
<li>Breaking change: calling <code>reset(return_info=True)</code> will now throw an error</li>
<li>Done to match Gymnasium (<a href="https://github.com/Farama-Foundation/Gymnasium/commit/3a8daafce113c6161190c0252c6a3a340cc38fd4">link</a>)</li>
<li>add aec_wrapper_fn by<a href="https://github.com/Kallinteris-Andreas"> @Kallinteris-Andreas</a> in<a href="https://github.com/Farama-Foundation/PettingZoo/pull/879"> #879</a></li>
<li>Waterworld increase maximum acceleration by<a href="https://github.com/jjshoots"> @jjshoots</a> in<a href="https://github.com/Farama-Foundation/PettingZoo/pull/882"> #882</a></li>
<li>Update MPE simple_spread agent reward by<a href="https://github.com/sushant1212"> @sushant1212</a> in<a href="https://github.com/Farama-Foundation/PettingZoo/pull/894"> #894</a></li>
</ul>
<h3>Documentation Updates:</h3>
<ul>
<li>Add a new CONTRIBUTING.md for documentation by<a href="https://github.com/mgoulao"> @mgoulao</a> in<a href="https://github.com/Farama-Foundation/PettingZoo/pull/883"> #883</a></li>
<li>Add usage examples for each environment type by<a href="https://github.com/elliottower"> @elliottower</a> in<a href="https://github.com/Farama-Foundation/PettingZoo/pull/906"> #906</a></li>
<li>Update third_party_envs.md by<a href="https://github.com/elliottower"> @elliottower</a> in<a href="https://github.com/Farama-Foundation/PettingZoo/pull/907"> #907</a></li>
<li>Add updated favicon to documentation website by<a href="https://github.com/mgoulao"> @mgoulao</a> in<a href="https://github.com/Farama-Foundation/PettingZoo/pull/880"> #880</a></li>
<li>Fix typo in EnvironmentCreation tutorial by<a href="https://github.com/elliottower"> @elliottower</a> in<a href="https://github.com/Farama-Foundation/PettingZoo/pull/903"> #903</a></li>
</ul>
<p><strong>Full Changelog</strong>: <a class="commit-link" href="https://github.com/Farama-Foundation/PettingZoo/compare/1.22.3...1.22.4"><tt>1.22.3...1.22.4</tt></a></p>

## 1.22.3

*Released on 2022-12-28 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.22.3) - [PyPI](https://pypi.org/project/pettingzoo/1.22.3/)*

<h2>What's Changed</h2>
<ul>
<li>Waterworld_v4: Fixed incorrect pursuer being selected when adding rewards by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/TheMikeste1/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/TheMikeste1">@TheMikeste1</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/855">https://github.com/Farama-Foundation/PettingZoo/pull/855</a></li>
<li>Remove AEC diagrams from environments pages by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/mgoulao/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/mgoulao">@mgoulao</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/856">https://github.com/Farama-Foundation/PettingZoo/pull/856</a></li>
<li>Add information about MAgent2 standalone package by @dsctt in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/857">https://github.com/Farama-Foundation/PettingZoo/pull/857</a></li>
<li>Switch flake8 from gitlab to github by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/RedTachyon/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/RedTachyon">@RedTachyon</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/858">https://github.com/Farama-Foundation/PettingZoo/pull/858</a></li>
<li>workflow fix by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/WillDudley/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/WillDudley">@WillDudley</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/867">https://github.com/Farama-Foundation/PettingZoo/pull/867</a></li>
<li>Versioning by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/mgoulao/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/mgoulao">@mgoulao</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/865">https://github.com/Farama-Foundation/PettingZoo/pull/865</a></li>
<li>Bump pillow from 9.2.0 to 9.3.0 in /tutorials/Ray by <a class="user-mention notranslate" data-hovercard-type="organization" data-hovercard-url="/orgs/dependabot/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/dependabot">@dependabot</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/859">https://github.com/Farama-Foundation/PettingZoo/pull/859</a></li>
<li><a href="https://github.com/Farama-Foundation/PettingZoo/security/dependabot/3">https://github.com/Farama-Foundation/PettingZoo/security/dependabot/3</a> by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/WillDudley/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/WillDudley">@WillDudley</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/869">https://github.com/Farama-Foundation/PettingZoo/pull/869</a></li>
<li>wrappers documentation: get <code>to_parallel</code> from utils.conversions by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/AndrewRWilliams/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/AndrewRWilliams">@AndrewRWilliams</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/870">https://github.com/Farama-Foundation/PettingZoo/pull/870</a></li>
<li>support Python 3.11 by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/WillDudley/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/WillDudley">@WillDudley</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/872">https://github.com/Farama-Foundation/PettingZoo/pull/872</a></li>
</ul>
<h2>New Contributors</h2>
<ul>
<li><a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/TheMikeste1/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/TheMikeste1">@TheMikeste1</a> made their first contribution in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/855">https://github.com/Farama-Foundation/PettingZoo/pull/855</a></li>
<li><a class="user-mention notranslate" data-hovercard-type="organization" data-hovercard-url="/orgs/dependabot/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/dependabot">@dependabot</a> made their first contribution in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/859">https://github.com/Farama-Foundation/PettingZoo/pull/859</a></li>
<li><a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/AndrewRWilliams/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/AndrewRWilliams">@AndrewRWilliams</a> made their first contribution in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/870">https://github.com/Farama-Foundation/PettingZoo/pull/870</a></li>
</ul>
<p><strong>Full Changelog</strong>: <a class="commit-link" href="https://github.com/Farama-Foundation/PettingZoo/compare/1.22.2...1.22.3"><tt>1.22.2...1.22.3</tt></a></p>

## 1.22.2

*Released on 2022-11-11 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.22.2) - [PyPI](https://pypi.org/project/pettingzoo/1.22.2/)*

<h2>What's Changed</h2>
<ul>
<li>Fixing for Issue <a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="1427988185" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/840" data-hovercard-type="issue" data-hovercard-url="/Farama-Foundation/PettingZoo/issues/840/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/issues/840">#840</a> by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/BolunDai0216/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/BolunDai0216">@BolunDai0216</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/841">https://github.com/Farama-Foundation/PettingZoo/pull/841</a></li>
<li>fix <a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="1429634641" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/845" data-hovercard-type="issue" data-hovercard-url="/Farama-Foundation/PettingZoo/issues/845/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/issues/845">#845</a> by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/WillDudley/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/WillDudley">@WillDudley</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/846">https://github.com/Farama-Foundation/PettingZoo/pull/846</a></li>
<li>added GitHub Issue Forms as proposed in <a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="1429498250" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/844" data-hovercard-type="issue" data-hovercard-url="/Farama-Foundation/PettingZoo/issues/844/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/issues/844">#844</a> by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/tobirohrer/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/tobirohrer">@tobirohrer</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/848">https://github.com/Farama-Foundation/PettingZoo/pull/848</a></li>
<li>Changed reward logic in Waterworld by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/BolunDai0216/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/BolunDai0216">@BolunDai0216</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/843">https://github.com/Farama-Foundation/PettingZoo/pull/843</a></li>
<li>ENH: add gui to chess by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/younik/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/younik">@younik</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/842">https://github.com/Farama-Foundation/PettingZoo/pull/842</a></li>
<li>change paradigm of parallel api loops by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/WillDudley/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/WillDudley">@WillDudley</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/847">https://github.com/Farama-Foundation/PettingZoo/pull/847</a></li>
<li>Remove magent docs artifacts by @dsctt in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/850">https://github.com/Farama-Foundation/PettingZoo/pull/850</a></li>
<li>tianshou tuts fixed by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/WillDudley/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/WillDudley">@WillDudley</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/852">https://github.com/Farama-Foundation/PettingZoo/pull/852</a></li>
<li>Overhaul env creation guide by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/WillDudley/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/WillDudley">@WillDudley</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/838">https://github.com/Farama-Foundation/PettingZoo/pull/838</a></li>
<li>Fix: set render_mode in tianshou tutorials (<a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="1439322115" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/853" data-hovercard-type="issue" data-hovercard-url="/Farama-Foundation/PettingZoo/issues/853/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/issues/853">#853</a>) by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/RaffaeleGalliera/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/RaffaeleGalliera">@RaffaeleGalliera</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/854">https://github.com/Farama-Foundation/PettingZoo/pull/854</a></li>
</ul>
<h2>New Contributors</h2>
<ul>
<li><a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/tobirohrer/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/tobirohrer">@tobirohrer</a> made their first contribution in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/848">https://github.com/Farama-Foundation/PettingZoo/pull/848</a></li>
<li><a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/RaffaeleGalliera/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/RaffaeleGalliera">@RaffaeleGalliera</a> made their first contribution in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/854">https://github.com/Farama-Foundation/PettingZoo/pull/854</a></li>
</ul>
<p><strong>Full Changelog</strong>: <a class="commit-link" href="https://github.com/Farama-Foundation/PettingZoo/compare/1.22.1...1.22.2"><tt>1.22.1...1.22.2</tt></a></p>

## 1.22.1

*Released on 2022-10-25 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.22.1) - [PyPI](https://pypi.org/project/pettingzoo/1.22.1/)*

<h2>What's Changed</h2>
<ul>
<li>Docs Update 2 by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/mgoulao/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/mgoulao">@mgoulao</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/817">https://github.com/Farama-Foundation/PettingZoo/pull/817</a></li>
<li>Remove average total reward from environments pages by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/mgoulao/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/mgoulao">@mgoulao</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/821">https://github.com/Farama-Foundation/PettingZoo/pull/821</a></li>
<li>Rename core to AEC by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/mgoulao/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/mgoulao">@mgoulao</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/822">https://github.com/Farama-Foundation/PettingZoo/pull/822</a></li>
<li>Add Google Analytics tag by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/mgoulao/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/mgoulao">@mgoulao</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/825">https://github.com/Farama-Foundation/PettingZoo/pull/825</a></li>
<li>Remove MAgent content by @dsctt in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/823">https://github.com/Farama-Foundation/PettingZoo/pull/823</a></li>
<li>This updates the setup and other things by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/jjshoots/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/jjshoots">@jjshoots</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/829">https://github.com/Farama-Foundation/PettingZoo/pull/829</a></li>
<li>Wd/tutorials ci by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/WillDudley/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/WillDudley">@WillDudley</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/831">https://github.com/Farama-Foundation/PettingZoo/pull/831</a></li>
<li>update logo, favicon, and fix broken links by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/mgoulao/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/mgoulao">@mgoulao</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/832">https://github.com/Farama-Foundation/PettingZoo/pull/832</a></li>
<li>Wd/tutorials ci by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/WillDudley/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/WillDudley">@WillDudley</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/833">https://github.com/Farama-Foundation/PettingZoo/pull/833</a></li>
<li>Bug fixes for Issue <a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="1401955248" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/818" data-hovercard-type="issue" data-hovercard-url="/Farama-Foundation/PettingZoo/issues/818/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/issues/818">#818</a> by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/BolunDai0216/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/BolunDai0216">@BolunDai0216</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/836">https://github.com/Farama-Foundation/PettingZoo/pull/836</a></li>
<li>Update docs by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/mgoulao/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/mgoulao">@mgoulao</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/837">https://github.com/Farama-Foundation/PettingZoo/pull/837</a></li>
<li>Fix ref to Gymnasium by @dsctt in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/839">https://github.com/Farama-Foundation/PettingZoo/pull/839</a></li>
</ul>
<p><strong>Full Changelog</strong>: <a class="commit-link" href="https://github.com/Farama-Foundation/PettingZoo/compare/1.22.0...1.22.1"><tt>1.22.0...1.22.1</tt></a></p>

## 1.22.0

*Released on 2022-10-07 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.22.0) - [PyPI](https://pypi.org/project/pettingzoo/1.22.0/)*

<p>Major API change: <code>done</code> -&gt; <code>termination</code> and <code>truncation</code>, matching Gymnasium's new API.<br>
The dependency <code>gym</code> has been switched with <code>gymnasium</code>, which is maintained.</p>
<h2>What's Changed</h2>
<ul>
<li>replace 'done' with 'termination, truncation' new logic by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/5cat/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/5cat">@5cat</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/802">https://github.com/Farama-Foundation/PettingZoo/pull/802</a></li>
<li>Update new Render API by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/younik/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/younik">@younik</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/800">https://github.com/Farama-Foundation/PettingZoo/pull/800</a></li>
<li>fix wrapper unwrapped thing by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/jjshoots/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/jjshoots">@jjshoots</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/808">https://github.com/Farama-Foundation/PettingZoo/pull/808</a></li>
<li>Update Sphinx theme by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/mgoulao/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/mgoulao">@mgoulao</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/804">https://github.com/Farama-Foundation/PettingZoo/pull/804</a></li>
<li>Update security permissions for GitHub workflows by @andrewtanJS in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/809">https://github.com/Farama-Foundation/PettingZoo/pull/809</a></li>
<li>Updated Waterworld by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/BolunDai0216/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/BolunDai0216">@BolunDai0216</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/807">https://github.com/Farama-Foundation/PettingZoo/pull/807</a></li>
<li>Docs API Update by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/WillDudley/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/WillDudley">@WillDudley</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/810">https://github.com/Farama-Foundation/PettingZoo/pull/810</a></li>
<li>Gymnasium dep by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/WillDudley/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/WillDudley">@WillDudley</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/814">https://github.com/Farama-Foundation/PettingZoo/pull/814</a></li>
</ul>
<h2>New Contributors</h2>
<ul>
<li><a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/5cat/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/5cat">@5cat</a> made their first contribution in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/802">https://github.com/Farama-Foundation/PettingZoo/pull/802</a></li>
<li><a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/younik/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/younik">@younik</a> made their first contribution in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/800">https://github.com/Farama-Foundation/PettingZoo/pull/800</a></li>
</ul>
<p><strong>Full Changelog</strong>: <a class="commit-link" href="https://github.com/Farama-Foundation/PettingZoo/compare/1.21.0...1.22.0"><tt>1.21.0...1.22.0</tt></a></p>

## 1.21.0

*Released on 2022-09-24 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.21.0) - [PyPI](https://pypi.org/project/pettingzoo/1.21.0/)*

<h2>What's Changed</h2>
<ol>
<li>As part of the Gym update to 0.26, the following change has been made:
<ul>
<li><code>done</code> -&gt; <code>termination</code> and <code>truncation</code>: The singular <code>done</code> signal has been changed to a <code>termination</code> and <code>truncation</code> signal, where <code>termination</code> dictates that the environment has ended due to meeting certain conditions, and <code>truncation</code> dictates that the environment has ended due to exceeding the time/frame limit.</li>
</ul>
</li>
<li>Butterfly/Prospector, Classic/Mahjong, Classic/Doudizhu, Classic/Backgammon, Classic/Checkers has been pulled.</li>
<li>Some QOL improvements for development, such as moving pyright to <code>pre-commit</code> and enforcing pydocstyle.</li>
<li>Massive website upgrade.</li>
</ol>
<h2>List of Changes</h2>
<ul>
<li>Fix concatvecenvs to work in proper process by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/jjshoots/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/jjshoots">@jjshoots</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/763">https://github.com/Farama-Foundation/PettingZoo/pull/763</a></li>
<li>Fix RPS render issue by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/jjshoots/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/jjshoots">@jjshoots</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/776">https://github.com/Farama-Foundation/PettingZoo/pull/776</a></li>
<li>Reduces the number of warnings by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/pseudo-rnd-thoughts/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/pseudo-rnd-thoughts">@pseudo-rnd-thoughts</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/777">https://github.com/Farama-Foundation/PettingZoo/pull/777</a></li>
<li>Pull Prospector by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/jjshoots/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/jjshoots">@jjshoots</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/779">https://github.com/Farama-Foundation/PettingZoo/pull/779</a></li>
<li>Remove a bunch of envs by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/jjshoots/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/jjshoots">@jjshoots</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/781">https://github.com/Farama-Foundation/PettingZoo/pull/781</a></li>
<li>Potentially fix 13 lines so it doesn't take &gt;6 hours to run by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/jjshoots/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/jjshoots">@jjshoots</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/782">https://github.com/Farama-Foundation/PettingZoo/pull/782</a></li>
<li>Move Pyright to <code>pre-commit</code> + add <code>pydocstyle</code> by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/kir0ul/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/kir0ul">@kir0ul</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/737">https://github.com/Farama-Foundation/PettingZoo/pull/737</a></li>
<li>Update pre-commit config by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/pseudo-rnd-thoughts/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/pseudo-rnd-thoughts">@pseudo-rnd-thoughts</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/787">https://github.com/Farama-Foundation/PettingZoo/pull/787</a></li>
<li>Update docs website to Sphinx by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/mgoulao/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/mgoulao">@mgoulao</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/780">https://github.com/Farama-Foundation/PettingZoo/pull/780</a></li>
<li>Update links to the new domain by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/mgoulao/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/mgoulao">@mgoulao</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/789">https://github.com/Farama-Foundation/PettingZoo/pull/789</a></li>
<li>Truncation Update by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/jjshoots/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/jjshoots">@jjshoots</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/767">https://github.com/Farama-Foundation/PettingZoo/pull/767</a></li>
<li>Update Gym version by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/WillDudley/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/WillDudley">@WillDudley</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/788">https://github.com/Farama-Foundation/PettingZoo/pull/788</a></li>
<li>More truncation fixes by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/jjshoots/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/jjshoots">@jjshoots</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/796">https://github.com/Farama-Foundation/PettingZoo/pull/796</a></li>
<li>Update simple_env.py by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/FilipinoGambino/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/FilipinoGambino">@FilipinoGambino</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/798">https://github.com/Farama-Foundation/PettingZoo/pull/798</a></li>
<li>Docs automation by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/mgoulao/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/mgoulao">@mgoulao</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/790">https://github.com/Farama-Foundation/PettingZoo/pull/790</a></li>
</ul>
<h2>New Contributors</h2>
<ul>
<li><a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/pseudo-rnd-thoughts/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/pseudo-rnd-thoughts">@pseudo-rnd-thoughts</a> made their first contribution in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/777">https://github.com/Farama-Foundation/PettingZoo/pull/777</a></li>
<li><a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/mgoulao/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/mgoulao">@mgoulao</a> made their first contribution in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/780">https://github.com/Farama-Foundation/PettingZoo/pull/780</a></li>
</ul>
<p><strong>Full Changelog</strong>: <a class="commit-link" href="https://github.com/Farama-Foundation/PettingZoo/compare/1.20.1...1.21.0"><tt>1.20.1...1.21.0</tt></a></p>

## 1.20.1

*Released on 2022-08-07 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.20.1) - [PyPI](https://pypi.org/project/pettingzoo/1.20.1/)*

<p>Refer to the previous version (1.20.0) for list of changes, this version simply exists due to technical problems with publishing to PyPI.</p>

## 1.20.0

*Released on 2022-08-07 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.20.0) - [PyPI](https://pypi.org/project/pettingzoo/1.20.0/)*

<h2>What's Changed</h2>
<ul>
<li>Black to pass master CI by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/jjshoots/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/jjshoots">@jjshoots</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/734">https://github.com/Farama-Foundation/PettingZoo/pull/734</a></li>
<li>Refactor Pytest multiple calls to a single call by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/kir0ul/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/kir0ul">@kir0ul</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/731">https://github.com/Farama-Foundation/PettingZoo/pull/731</a></li>
<li>Change MPE rendering to use Pygame instead of pyglet <a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="1283078011" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/732" data-hovercard-type="issue" data-hovercard-url="/Farama-Foundation/PettingZoo/issues/732/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/issues/732">#732</a>  by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/WillDudley/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/WillDudley">@WillDudley</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/738">https://github.com/Farama-Foundation/PettingZoo/pull/738</a></li>
<li>Remove pyglet and buggy dependency in Multiwalker by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/jjshoots/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/jjshoots">@jjshoots</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/739">https://github.com/Farama-Foundation/PettingZoo/pull/739</a></li>
<li>Add EzPickle to MPE by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/jjshoots/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/jjshoots">@jjshoots</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/741">https://github.com/Farama-Foundation/PettingZoo/pull/741</a></li>
<li>Fix incorrect observation dict key in documentation by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/bkrl/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/bkrl">@bkrl</a> in <a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="1322928496" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/743" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/743/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/743">#743</a></li>
<li>Temporarily remove waterworld from tests and also disable environment. by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/jjshoots/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/jjshoots">@jjshoots</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/749">https://github.com/Farama-Foundation/PettingZoo/pull/749</a></li>
<li>Fix broken atari environment path by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/manu-hoffmann/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/manu-hoffmann">@manu-hoffmann</a> in <a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="1324450156" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/747" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/747/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/747">#747</a></li>
<li>Complete Atari Envs path fix by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/jjshoots/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/jjshoots">@jjshoots</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/750">https://github.com/Farama-Foundation/PettingZoo/pull/750</a></li>
<li>Correct MPE requirements to reflect PR #738 by <a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/WillDudley/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/WillDudley">@WillDudley</a> in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/748">https://github.com/Farama-Foundation/PettingZoo/pull/748</a></li>
</ul>
<h2>New Contributors</h2>
<ul>
<li><a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/WillDudley/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/WillDudley">@WillDudley</a> made their first contribution in <a href="https://github.com/Farama-Foundation/PettingZoo/pull/738">https://github.com/Farama-Foundation/PettingZoo/pull/738</a></li>
<li><a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/bkrl/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/bkrl">@bkrl</a> made their first contribution in <a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="1322928496" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/743" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/743/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/743">#743</a></li>
<li><a class="user-mention notranslate" data-hovercard-type="user" data-hovercard-url="/users/manu-hoffmann/hovercard" data-octo-click="hovercard-link-click" data-octo-dimensions="link_type:self" href="https://github.com/manu-hoffmann">@manu-hoffmann</a> made their first contribution in <a class="issue-link js-issue-link" data-error-text="Failed to load title" data-id="1324450156" data-permission-text="Title is private" data-url="https://github.com/Farama-Foundation/PettingZoo/issues/747" data-hovercard-type="pull_request" data-hovercard-url="/Farama-Foundation/PettingZoo/pull/747/hovercard" href="https://github.com/Farama-Foundation/PettingZoo/pull/747">#747</a></li>
</ul>
<p><strong>Full Changelog</strong>: <a class="commit-link" href="https://github.com/Farama-Foundation/PettingZoo/compare/1.19.1...1.20.0"><tt>1.19.1...1.20.0</tt></a></p>

## 1.19.1

*Released on 2022-06-21 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.19.1) - [PyPI](https://pypi.org/project/pettingzoo/1.19.1/)*

<ul>
<li>Update Gym requirement version</li>
</ul>

## 1.19.0

*Released on 2022-06-21 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.19.0) - [PyPI](https://pypi.org/project/pettingzoo/1.19.0/)*

<ul>
<li>Streamlined all envs to have consistent folder structures</li>
<li>Added <code>info</code> as output of <code>reset</code> to be consistent with new Gym API</li>
</ul>

## 0.18.1: 1.18.1

*Released on 2022-04-29 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/0.18.1) - [PyPI](https://pypi.org/project/pettingzoo/0.18.1/)*

<ul>
<li>Massive overhaul to Knight Archers Zombies, version bumped</li>
<li>Changed Atari games to use minimal observation space by default, all versions bumped</li>
<li>Large bug fix to all MAgent environments, versions bumped</li>
<li>MAgent environments now have Windows binaries</li>
<li>Removed Prison environment</li>
<li>Multiwalker bug fix, version bumped</li>
<li>Large number of test fixes</li>
<li>Removed manual_control with new manual_policy method</li>
<li>Converted seed method to argument to reset to match new Gym API</li>
</ul>
<p>(The PettingZoo 1.18.0 release never existed due to technical issues)</p>

## 1.17.0

*Released on 2022-03-15 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.17.0) - [PyPI](https://pypi.org/project/pettingzoo/1.17.0/)*

<ul>
<li>Changed metadata naming scheme to match gym. In particular <code>render.modes</code> -&gt; <code>render_modes</code> and <code>video.frames_per_second</code> -&gt; <code>render_fps</code></li>
<li>Fixed bad pettingzoo import error messages caused by autodeprication logic</li>
</ul>

## 1.16.0

*Released on 2022-03-05 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.16.0) - [PyPI](https://pypi.org/project/pettingzoo/1.16.0/)*

<ul>
<li>KAZ: Code rewrite and numerous fixes, added manual control capabililty</li>
<li>Supports changes to seeding in gym 0.22.0</li>
<li>Fixed prison state space, bumped version</li>
<li>Fixed battlefield state space</li>
<li>Increased default cycles in api tests (making them catch more errors than before)</li>
<li>Added turn-based to parallel wrapper</li>
<li>Moved magent render logic to Magent repo</li>
</ul>

## 1.15.0

*Released on 2022-01-28 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.15.0) - [PyPI](https://pypi.org/project/pettingzoo/1.15.0/)*

<ul>
<li>Bug fixes to KAZ, pistonball, multiwalker, cooperative pong. Versions bumped.</li>
<li>Removed logo from gather, version bumped.</li>
<li>Added FPS attribute to all environments to make rendering easier.</li>
<li>Multiwalker now uses pygame instead of pyglet for rendering</li>
<li>Renamed to_parallel and from_parallel to aec_to_parallel and parallel_to_aec</li>
<li>Added is_parallelizable metadata to ensure that the aec_to_parallel wrapper is not misused</li>
<li>Fixed the API tests to better support agent generation</li>
</ul>

## 1.14.0

*Released on 2021-12-05 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.14.0) - [PyPI](https://pypi.org/project/pettingzoo/1.14.0/)*

<p>-Bug fixes and partial redesign to pursuit environment logic and rendering. Environment is now learnable, version bumped<br>
-Bug fixes and reward function redesign for cooperative pong environment, version bumped<br>
-Ball moving into the left column due to physics engine imprecision in pistonball no longer gives additional reward, version bumped<br>
-PyGame version bumped, no environment version bumps needed<br>
-Python 3.10 support<br>
-Fixed parallel API tests to allow environments without possible_agents</p>

## 1.13.1

*Released on 2021-10-19 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.13.1) - [PyPI](https://pypi.org/project/pettingzoo/1.13.1/)*

<ul>
<li>Fixed unnecessary warnings generated about observation and action spaces</li>
<li>Upstreamed new rlcard version with new texas holdem no limit implementation, bumped version to v6</li>
<li>Updated python chess dependency, bumped version to v5</li>
<li>Dropped support for python 3.6, added official support for 3.9</li>
<li>Various documentation fixes</li>
</ul>

## 1.12.0

*Released on 2021-10-08 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.12.0) - [PyPI](https://pypi.org/project/pettingzoo/1.12.0/)*

<ul>
<li>API changes
<ul>
<li>new <code>observation_space(agent)</code>, <code>action_space(agent)</code> methods that retreive the static space for an agent</li>
<li><code>possible_agents</code>, <code>observation_spaces</code>, <code>action_spaces</code> attributes made optional. Wrappers pass these attributes through if they exist.</li>
<li>parallel environment's <code>agents</code> list contains agents to take next step, instead of agents that took previous step.</li>
<li>Generated agents now allowed, agents can be created any time during an episode. Note that agents cannot resurect, once they are done, they cannot be readded to the environment.</li>
</ul>
</li>
<li>Fixed unexpected behavior with close method in pursuit environment</li>
<li>Removed pygame loading messages</li>
<li>Fix pillow dependency issue</li>
<li>Removed local ratio arg from pistonball environment</li>
<li>Gym 0.21.0 support</li>
<li>Better code formatting (isort, etc.)</li>
</ul>

## 1.11.1

*Released on 2021-08-19 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.11.1) - [PyPI](https://pypi.org/project/pettingzoo/1.11.1/)*

<ul>
<li>Fix scipy and pyglet dependencies for sisl environments</li>
<li>Fix pistonball rendering (no version bumps)</li>
<li>Update rlcard to v1.0.4 with a fix for texas hold'em no limit; bump version</li>
</ul>

## 1.11.0

*Released on 2021-08-02 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.11.0) - [PyPI](https://pypi.org/project/pettingzoo/1.11.0/)*

<p>-Upgraded to RLCard 1.0.3, bumped all versions. Also added support for num_players in RLcard based environments which can have variable numbers of players.<br>
-Fixed Go and Chess observation spaces, bumped versions<br>
-Minor Go rendering fix<br>
-Fix PyGame dependency in classic (used for rendering)<br>
-Fixed images being loaded into slow PyGame data structures, resulting in substantial speedups in certain Butterfly games (no version bump needed)<br>
-Fix odd cache problem using RGB rendering in cooperative pong<br>
-Misc fixes to tests and warning messages</p>

## 1.10.0

*Released on 2021-07-17 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.10.0) - [PyPI](https://pypi.org/project/pettingzoo/1.10.0/)*

<ul>
<li>Added continuous action support for MPE environments as an argument</li>
<li>Added pixel art rendering for Texas Hold'em No Limit, Rock Paper Scissors and Go</li>
<li>Fixed pixel art rendering in Connect Four</li>
<li>Fixed bug in order of black/white pieces in Go observation space, bumped version</li>
<li>Changed observation in cooperative pong to include entire screen, bumped version</li>
</ul>

## 1.9.0

*Released on 2021-06-12 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.9.0) - [PyPI](https://pypi.org/project/pettingzoo/1.9.0/)*

<ul>
<li>Created no action timer for pong to encourage players to serve (before there was no penalty to stalling the game forever). Bumped version of all pong environments (pong, basketball_pong, volleyball_pong, foozpong, quadrapong)</li>
<li>Fixed Multiwalker collision bug, bumped version</li>
<li>Add state method to Magent and MPE</li>
<li>Merged rock paper scissors and rock paper scissors lizard spock into a single environment that takes the number of actions as an argument, and adds the n_cycles argument to allow for a single game to be sequential. Bumped version</li>
<li>Removed depricated env_done method</li>
<li>Fixed order of channels in combined_arms observation</li>
<li>Added pixel art based RGB rendering to connect four. This will also be added to rock paper scissors, Go and Texas Holdem in upcoming releases</li>
<li>Moved pettingzoo CI test files outside of the repo</li>
<li>Changed max cycles test to be more robust under agent death</li>
</ul>

## 1.8.2

*Released on 2021-05-14 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.8.2) - [PyPI](https://pypi.org/project/pettingzoo/1.8.2/)*

<ul>
<li>fixed multiwalker bug, bumped environment version.</li>
<li>Added support for custom render modes in render_test</li>
</ul>

## 1.8.1

*Released on 2021-04-16 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.8.1) - [PyPI](https://pypi.org/project/pettingzoo/1.8.1/)*

<ul>
<li>Added argument to seed test to disable the seed()-reset() test. Docs updated.</li>
<li>Minor changes to MAgent rendering</li>
</ul>

## 1.8.0

*Released on 2021-04-04 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.8.0) - [PyPI](https://pypi.org/project/pettingzoo/1.8.0/)*

<ul>
<li>Fixed arbitrary calls to observe() in classic games (especially tictactoe and connect 4)</li>
<li>Fixed documentation for tictactoe and pistonball</li>
</ul>

## 1.7.0

*Released on 2021-03-27 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.7.0) - [PyPI](https://pypi.org/project/pettingzoo/1.7.0/)*

<ul>
<li>Fixed MAgent bugs and changed default to non-minimap mode, bumped versions.</li>
<li>Fix transient installation error.</li>
</ul>

## 1.6.1

*Released on 2021-03-08 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.6.1) - [PyPI](https://pypi.org/project/pettingzoo/1.6.1/)*

<p>Minor miscellaneous fixes and small feature additions:</p>
<ul>
<li>Added .unwrapped</li>
<li>Minor fix to from_parallel</li>
<li>removed warning from close()</li>
<li>fixed random demo</li>
<li>fixed prison manual control</li>
</ul>

## 1.6.0

*Released on 2021-02-21 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.6.0) - [PyPI](https://pypi.org/project/pettingzoo/1.6.0/)*

<ul>
<li>Changed default values of max_cycles in pistonball, prison, prospector</li>
<li>Changed pistonball default mode to continuous and changed default value for local_ratio</li>
<li>Refactored externally facing tests and utils</li>
<li>Bumped pymunk version to 6.0.0 and bumped versions of all environments which depend on pymunk</li>
<li>Added state() and state_space to API, implemented methods in butterfly environments</li>
<li>Various small bug fixes in butterfly environments.</li>
<li>Documentation updates.</li>
</ul>

## 1.5.2

*Released on 2021-01-29 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.5.2) - [PyPI](https://pypi.org/project/pettingzoo/1.5.2/)*

<p>Fix miscellaneous annoying loading messages for butterfly environments. Improvements to save_obs and related functionality. Fixes to KAZ.</p>

## 1.5.1

*Released on 2021-01-13 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.5.1) - [PyPI](https://pypi.org/project/pettingzoo/1.5.1/)*

<p>Fixes MPE rendering dependency, fixes minor left over dependencies on six, fixes issues when pickling Pistonball. No versions were bumped.</p>

## 1.5.0

*Released on 2021-01-05 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.5.0) - [PyPI](https://pypi.org/project/pettingzoo/1.5.0/)*

<p>Refactors tests to be generally usable by third party environments. Added average reward calculating util, and made minor improvements to random_demo and save_obs utils. Removed black death argument from KAZ (it's now a wrapper in supersuit). Redid how illegal actions are handled in classic, by making observations dictionaries where one element is the observation and the other is a proper illegal action mask. Pistonball was refactored for readability, to run faster and to allow the number of pistons to be varied via argument. Waterworld was completely refactored with various major fixes. RLCard version was bumped (and includes bug fixes impacting environments). MAgent rendering looks much better now (versions not bumped). Major bug in the observation space of pursuit is fixed. Add Python 3.9 support. Update Gym version. Fixed multiwalker observation space, for good this time, and made large improvements to code quality. Removed NaN wrapper.</p>

## 1.4.2

*Released on 2020-11-26 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.4.2) - [PyPI](https://pypi.org/project/pettingzoo/1.4.2/)*

<p>Pistonball reward and miscellaneous problems. Fixed KAZ observation and rendering issues. Fix Cooperative Pong issues with rendering. Fixed default parameters in Hanabi. Fixed multiwalker rewards, added arguments. Changed combined_arms observation and rewards, tiger_deer rewards. Added more arguments to all MAgent environments.</p>

## 1.4.0

*Released on 2020-11-07 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.4.0) - [PyPI](https://pypi.org/project/pettingzoo/1.4.0/)*

<p>General: Substantial API upgrades (see <a href="https://www.pettingzoo.ml/api" rel="nofollow">https://www.pettingzoo.ml/api</a>), overhaul of the handling of agent death. In particular, the agents list now only contains live agents (agents which have not been done). Moved significant logic from wrappers to raw environment. Renamed max_frames to max_cycles and made the meaning of this argument consistent across all environments.</p>
<p>Atari: Fixed entombed_cooperative rewards, add support for custom ROM directory specification</p>
<p>Butterfly: Bug fixes in all environment, bumped PyGame and PyMunk versions</p>
<p>Classic: Bumped RLCard version, fixed default observation space for many environments depending on RLCard</p>
<p>SISL: Bug fixes in all environments</p>
<p>MAgent: Fixes to observation space of all environments</p>
<p>Bumped versions of all environments. There hopefully will be no more major API changes after this.</p>
