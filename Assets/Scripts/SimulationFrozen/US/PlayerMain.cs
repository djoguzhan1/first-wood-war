using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using Boo.Lang.Runtime;
using CompilerGenerated;
using UnityEngine;

[Serializable]
public class PlayerMain : IgnoreTime
{
	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024_chooseTurret_00241617 : GenericGenerator<object>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<object>, IEnumerator
		{
			internal PlayerMain _0024self__00241618;

			public _0024(PlayerMain self_)
			{
				_0024self__00241618 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					result = ((_0024self__00241618.hidingTurretWindow ? YieldDefault(3) : YieldDefault(2)) ? 1 : 0);
					break;
				case 3:
					_0024self__00241618.chooseTurretProcessing = false;
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal PlayerMain _0024self__00241619;

		public _0024_chooseTurret_00241617(PlayerMain self_)
		{
			_0024self__00241619 = self_;
		}

		public override IEnumerator<object> GetEnumerator()
		{
			return new _0024(_0024self__00241619);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024showVillageWindow_00241620 : GenericGenerator<Coroutine>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<Coroutine>, IEnumerator
		{
			internal ItemsWindow _0024iw_00241621;

			internal GateButton _0024infoButton_00241622;

			internal GateButton _0024gb_00241623;

			internal GameObject _0024panelButton_00241624;

			internal BuildingUnit _0024unitData_00241625;

			internal UnitDataBranchItem _0024ud_00241626;

			internal int _0024i_00241627;

			internal IEnumerator _0024_0024iterator_00241152_00241628;

			internal VillageMain _0024villageMain_00241629;

			internal PlayerMain _0024self__00241630;

			public _0024(VillageMain villageMain, PlayerMain self_)
			{
				_0024villageMain_00241629 = villageMain;
				_0024self__00241630 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if (!Players.waitTrebuchetTarget && (bool)_0024self__00241630.panelVillages)
					{
						_0024iw_00241621 = ((ItemsWindow)_0024self__00241630.panelVillages.GetComponent(typeof(ItemsWindow))) as ItemsWindow;
						if (_0024iw_00241621.canShow() && !App.isPaused() && !_0024self__00241630.villageBuildSelected)
						{
							_0024self__00241630.villageBuildSelected = true;
							if ((bool)_0024villageMain_00241629.unitPosition)
							{
								_0024self__00241630.villageBuildPosition = _0024villageMain_00241629.unitPosition.position;
							}
							App.pauseCamera();
							_0024infoButton_00241622 = null;
							_0024gb_00241623 = null;
							_0024_0024iterator_00241152_00241628 = _0024self__00241630.panelVillages.GetComponentsInChildren(typeof(GateButton), includeInactive: true).GetEnumerator();
							while (_0024_0024iterator_00241152_00241628.MoveNext())
							{
								object obj = _0024_0024iterator_00241152_00241628.Current;
								if (!(obj is GateButton))
								{
									obj = RuntimeServices.Coerce(obj, typeof(GateButton));
								}
								_0024gb_00241623 = (GateButton)obj;
								if (_0024gb_00241623.index >= 0)
								{
									UnityEngine.Object.Destroy(_0024gb_00241623.gameObject);
								}
								else
								{
									_0024infoButton_00241622 = _0024gb_00241623;
								}
							}
							result = (YieldDefault(2) ? 1 : 0);
							break;
						}
					}
					goto case 1;
				case 2:
					_0024panelButton_00241624 = null;
					_0024unitData_00241625 = null;
					_0024ud_00241626 = null;
					if (_0024villageMain_00241629.unitPoint && _0024villageMain_00241629.playerId == App.playerId && !RuntimeServices.EqualityOperator(_0024villageMain_00241629.unitsToBuild, null))
					{
						for (_0024i_00241627 = 0; _0024i_00241627 < _0024villageMain_00241629.unitsToBuild.Length; _0024i_00241627++)
						{
							_0024ud_00241626 = GlobalUnitList.getUnitItemData(_0024villageMain_00241629.unitsToBuild[_0024i_00241627].branch, _0024villageMain_00241629.unitsToBuild[_0024i_00241627].level) as UnitDataBranchItem;
							_0024unitData_00241625 = _0024ud_00241626.getUnitData();
							_0024panelButton_00241624 = (GameObject)UnityEngine.Object.Instantiate(Resources.Load("Interface/Prefabs/PanelButtonVillage") as GameObject, Vector3.zero, Quaternion.identity);
							_0024panelButton_00241624.transform.parent = _0024self__00241630.panelVillages.transform;
							UnityEngine.Object.Destroy(((UIPanel)_0024panelButton_00241624.GetComponent(typeof(UIPanel))) as UIPanel);
							_0024panelButton_00241624.name = "Button" + _0024i_00241627;
							_0024gb_00241623 = ((GateButton)_0024panelButton_00241624.GetComponent(typeof(GateButton))) as GateButton;
							if ((bool)_0024gb_00241623)
							{
								(((ItemWindow)_0024gb_00241623.GetComponent(typeof(ItemWindow))) as ItemWindow).init();
								_0024gb_00241623.index = _0024i_00241627;
								_0024gb_00241623.init(_0024i_00241627, _0024ud_00241626);
								_0024gb_00241623.setCost(Skills.getValue(_0024self__00241630.playerId, "units.cost", _0024unitData_00241625.cost.wood));
								_0024gb_00241623.setIcon(_0024unitData_00241625.icon(_0024self__00241630.playerId));
								_0024gb_00241623.setTitle(_0024ud_00241626.title);
								_0024gb_00241623.setDescription(_0024ud_00241626.text);
								_0024gb_00241623.setInactive();
							}
							_0024panelButton_00241624.transform.localPosition = Vector3.zero;
							_0024panelButton_00241624.transform.localRotation = Quaternion.identity;
							_0024panelButton_00241624.transform.localScale = Vector3.one;
						}
					}
					_0024infoButton_00241622.transform.localPosition = Vector3.zero;
					_0024infoButton_00241622.transform.localRotation = Quaternion.identity;
					_0024infoButton_00241622.transform.localScale = Vector3.one;
					_0024self__00241630.linkerVillageCurrent = _0024villageMain_00241629;
					_0024self__00241630.linkerVillageWindow = ((LinkerVillageInfo)_0024infoButton_00241622.GetComponent(typeof(LinkerVillageInfo))) as LinkerVillageInfo;
					if (_0024self__00241630.linkerVillageWindow != null)
					{
						_0024infoButton_00241622.init(-1, null);
						_0024self__00241630.updateVillageInfo(_0024villageMain_00241629);
					}
					_0024self__00241630.villageBuildingObjectViewID = _0024villageMain_00241629.NSView.getViewID();
					_0024iw_00241621.playerMain = _0024self__00241630;
					_0024iw_00241621.buildingMain = _0024self__00241630.buildingMain;
					_0024iw_00241621.reinit();
					result = (Yield(3, _0024self__00241630.StartCoroutine_Auto(_0024iw_00241621.hide(immediate: true))) ? 1 : 0);
					break;
				case 3:
					result = (Yield(4, _0024self__00241630.StartCoroutine_Auto(_0024iw_00241621.show(_0024villageMain_00241629.transform))) ? 1 : 0);
					break;
				case 4:
					_0024infoButton_00241622.setActive();
					_0024self__00241630.villageBuildWindowUpdate();
					_0024self__00241630.updateVillageInfo(_0024villageMain_00241629);
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal VillageMain _0024villageMain_00241631;

		internal PlayerMain _0024self__00241632;

		public _0024showVillageWindow_00241620(VillageMain villageMain, PlayerMain self_)
		{
			_0024villageMain_00241631 = villageMain;
			_0024self__00241632 = self_;
		}

		public override IEnumerator<Coroutine> GetEnumerator()
		{
			return new _0024(_0024villageMain_00241631, _0024self__00241632);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024hideVillageWindow_00241633 : GenericGenerator<Coroutine>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<Coroutine>, IEnumerator
		{
			internal ItemsWindow _0024iw_00241634;

			internal PlayerMain _0024self__00241635;

			public _0024(PlayerMain self_)
			{
				_0024self__00241635 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if (!(_0024self__00241635.panelVillages == null))
					{
						_0024iw_00241634 = ((ItemsWindow)_0024self__00241635.panelVillages.GetComponent(typeof(ItemsWindow))) as ItemsWindow;
						if ((!_0024self__00241635.villageBuildSelected || _0024iw_00241634.canHide()) && !App.isPaused() && !_0024self__00241635.hidingVillageWindow)
						{
							_0024self__00241635.hidingVillageWindow = true;
							if (_0024self__00241635.linkerVillageCurrent != null)
							{
								_0024self__00241635.linkerVillageCurrent.onVillageWindowClose();
							}
							if (_0024self__00241635.villageBuildSelected)
							{
								result = (Yield(2, _0024self__00241635.StartCoroutine_Auto(_0024iw_00241634.hide())) ? 1 : 0);
								break;
							}
							goto case 2;
						}
					}
					goto case 1;
				case 2:
					_0024self__00241635.villageBuildSelected = false;
					App.playCamera();
					if (_0024self__00241635.linkerVillageWindow != null)
					{
						_0024self__00241635.linkerVillageWindow.onHide();
					}
					result = (YieldDefault(3) ? 1 : 0);
					break;
				case 3:
					_0024self__00241635.hidingVillageWindow = false;
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal PlayerMain _0024self__00241636;

		public _0024hideVillageWindow_00241633(PlayerMain self_)
		{
			_0024self__00241636 = self_;
		}

		public override IEnumerator<Coroutine> GetEnumerator()
		{
			return new _0024(_0024self__00241636);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024_hideTurretWindow_00241637 : GenericGenerator<Coroutine>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<Coroutine>, IEnumerator
		{
			internal ItemsWindow _0024iw_00241638;

			internal ItemsWindow _0024iwUpgrade_00241639;

			internal PlayerMain _0024self__00241640;

			public _0024(ItemsWindow iw, ItemsWindow iwUpgrade, PlayerMain self_)
			{
				_0024iw_00241638 = iw;
				_0024iwUpgrade_00241639 = iwUpgrade;
				_0024self__00241640 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if (_0024self__00241640.turretBuildSelected)
					{
						result = (Yield(2, _0024self__00241640.StartCoroutine_Auto(_0024iw_00241638.hide())) ? 1 : 0);
						break;
					}
					goto case 2;
				case 2:
					if (_0024self__00241640.turretUpgradeSelected)
					{
						result = (Yield(3, _0024self__00241640.StartCoroutine_Auto(_0024iwUpgrade_00241639.hide())) ? 1 : 0);
						break;
					}
					goto case 3;
				case 3:
					_0024self__00241640.turretBuildSelected = false;
					_0024self__00241640.turretUpgradeSelected = false;
					_0024self__00241640.turretCurrentObject = null;
					_0024self__00241640.turretObject = null;
					_0024self__00241640.currentTurretObject = null;
					_0024self__00241640.currentTurretFullCost = 0;
					App.playCamera();
					result = (YieldDefault(4) ? 1 : 0);
					break;
				case 4:
					_0024self__00241640.hidingTurretWindow = false;
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal ItemsWindow _0024iw_00241641;

		internal ItemsWindow _0024iwUpgrade_00241642;

		internal PlayerMain _0024self__00241643;

		public _0024_hideTurretWindow_00241637(ItemsWindow iw, ItemsWindow iwUpgrade, PlayerMain self_)
		{
			_0024iw_00241641 = iw;
			_0024iwUpgrade_00241642 = iwUpgrade;
			_0024self__00241643 = self_;
		}

		public override IEnumerator<Coroutine> GetEnumerator()
		{
			return new _0024(_0024iw_00241641, _0024iwUpgrade_00241642, _0024self__00241643);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024showTurretWindow_00241644 : GenericGenerator<Coroutine>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<Coroutine>, IEnumerator
		{
			internal ItemsWindow _0024iw_00241645;

			internal BuildingPlace _0024buildingPlace_00241646;

			internal PlayerMain _0024self__00241647;

			public _0024(BuildingPlace buildingPlace, PlayerMain self_)
			{
				_0024buildingPlace_00241646 = buildingPlace;
				_0024self__00241647 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if (!Players.waitTrebuchetTarget && (bool)_0024self__00241647.panelTurrets)
					{
						_0024iw_00241645 = ((ItemsWindow)_0024self__00241647.panelTurrets.GetComponent(typeof(ItemsWindow))) as ItemsWindow;
						if (_0024iw_00241645.canShow() && !App.isPaused() && !_0024self__00241647.turretBuildSelected)
						{
							_0024self__00241647.currentTurretBuildingPlace = _0024buildingPlace_00241646;
							_0024self__00241647.turretBuildSelected = true;
							_0024self__00241647.turretUpgradeSelected = false;
							App.pauseCamera();
							_0024self__00241647.turretBuildingObjectViewID = _0024buildingPlace_00241646.NSView.getViewID();
							_0024iw_00241645.playerMain = _0024self__00241647;
							_0024iw_00241645.reinit();
							result = (Yield(2, _0024self__00241647.StartCoroutine_Auto(_0024iw_00241645.hide(immediate: true))) ? 1 : 0);
							break;
						}
					}
					goto case 1;
				case 2:
					_0024self__00241647.StartCoroutine_Auto(_0024iw_00241645.show(_0024buildingPlace_00241646.transform));
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal BuildingPlace _0024buildingPlace_00241648;

		internal PlayerMain _0024self__00241649;

		public _0024showTurretWindow_00241644(BuildingPlace buildingPlace, PlayerMain self_)
		{
			_0024buildingPlace_00241648 = buildingPlace;
			_0024self__00241649 = self_;
		}

		public override IEnumerator<Coroutine> GetEnumerator()
		{
			return new _0024(_0024buildingPlace_00241648, _0024self__00241649);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024_sellTower_00241650 : GenericGenerator<object>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<object>, IEnumerator
		{
			internal PlayerMain _0024self__00241651;

			public _0024(PlayerMain self_)
			{
				_0024self__00241651 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					result = (YieldDefault(2) ? 1 : 0);
					break;
				case 2:
					_0024self__00241651.sellingTower = false;
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal PlayerMain _0024self__00241652;

		public _0024_sellTower_00241650(PlayerMain self_)
		{
			_0024self__00241652 = self_;
		}

		public override IEnumerator<object> GetEnumerator()
		{
			return new _0024(_0024self__00241652);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024upgradeTower_00241653 : GenericGenerator<object>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<object>, IEnumerator
		{
			internal PlayerResources _0024cost_00241654;

			internal TurretInfo _0024towerDataNew_00241655;

			internal TurretInfo _0024towerDataOld_00241656;

			internal int _0024towerBranch_00241657;

			internal int _0024towerIndex_00241658;

			internal UnitDataBranchItem _0024turretUpgradeObject_00241659;

			internal PlayerMain _0024self__00241660;

			public _0024(UnitDataBranchItem turretUpgradeObject, PlayerMain self_)
			{
				_0024turretUpgradeObject_00241659 = turretUpgradeObject;
				_0024self__00241660 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if (_0024self__00241660.upgradingTower)
					{
						goto case 1;
					}
					_0024self__00241660.upgradingTower = true;
					if (!RuntimeServices.EqualityOperator(_0024self__00241660.turretCurrentInfo, null) && _0024self__00241660.turretCurrentObject != null && _0024turretUpgradeObject_00241659 != null && _0024self__00241660.turretObject != null && !_0024self__00241660.turretCurrentInfo.place.turretBuilding.working)
					{
						_0024cost_00241654 = _0024turretUpgradeObject_00241659.getUpgradeCost(UnitDataBranchType.Tower, inGame: true);
						_0024towerDataNew_00241655 = _0024turretUpgradeObject_00241659.getTowerData();
						_0024towerDataOld_00241656 = _0024self__00241660.turretCurrentObject.getTowerData();
						_0024cost_00241654.wood += _0024towerDataOld_00241656.getRepairCost();
						if (_0024self__00241660.resources.canSpent(Skills.getValue(_0024self__00241660.playerId, "towers.upgrade.cost", _0024cost_00241654)))
						{
							_0024self__00241660.resources.spent(Skills.getValue(_0024self__00241660.playerId, "towers.upgrade.cost", _0024cost_00241654));
							GlobalEvents.OnResourcesSpent(_0024self__00241660.playerId, Skills.getValue(_0024self__00241660.playerId, "towers.upgrade.cost", _0024cost_00241654));
							GlobalEvents.OnGateUpgrade(_0024self__00241660.playerId, _0024towerDataNew_00241655);
							_0024towerBranch_00241657 = _0024turretUpgradeObject_00241659.getBranch();
							_0024towerIndex_00241658 = _0024turretUpgradeObject_00241659.getLevel();
							Players.buildTurretRPC(_0024self__00241660.playerId, NSTargets.All, NS.allocateViewID(), _0024self__00241660.turretBuildingObjectViewID, _0024towerBranch_00241657, _0024towerIndex_00241658, towerUpgrade: true);
							_0024self__00241660.turretObject.destroy(forUpgrade: true);
						}
					}
					_0024self__00241660.hideTurretWindow();
					result = (YieldDefault(2) ? 1 : 0);
					break;
				case 2:
					_0024self__00241660.upgradingTower = false;
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal UnitDataBranchItem _0024turretUpgradeObject_00241661;

		internal PlayerMain _0024self__00241662;

		public _0024upgradeTower_00241653(UnitDataBranchItem turretUpgradeObject, PlayerMain self_)
		{
			_0024turretUpgradeObject_00241661 = turretUpgradeObject;
			_0024self__00241662 = self_;
		}

		public override IEnumerator<object> GetEnumerator()
		{
			return new _0024(_0024turretUpgradeObject_00241661, _0024self__00241662);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024showTurretUpgradeWindow_00241663 : GenericGenerator<Coroutine>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<Coroutine>, IEnumerator
		{
			internal ItemsWindow _0024iw_00241664;

			internal BuildingMain _0024bm_00241665;

			internal TurretBuilding _0024tInfo_00241666;

			internal string _0024uid_00241667;

			internal GateButton _0024sellButton_00241668;

			internal GateButton _0024gb_00241669;

			internal GameObject _0024panelButton_00241670;

			internal TurretInfo _0024towerData_00241671;

			internal UnitDataBranchItem _0024ud_00241672;

			internal int _0024i_00241673;

			internal IEnumerator _0024_0024iterator_00241154_00241674;

			internal GameObject _0024turretObj_00241675;

			internal PlayerMain _0024self__00241676;

			public _0024(GameObject turretObj, PlayerMain self_)
			{
				_0024turretObj_00241675 = turretObj;
				_0024self__00241676 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if (!Players.waitTrebuchetTarget && (bool)_0024self__00241676.panelUpgradesTurrets)
					{
						_0024iw_00241664 = ((ItemsWindow)_0024self__00241676.panelUpgradesTurrets.GetComponent(typeof(ItemsWindow))) as ItemsWindow;
						if (_0024iw_00241664.canShow() && !App.isPaused() && !_0024self__00241676.turretUpgradeSelected)
						{
							_0024bm_00241665 = ((BuildingMain)_0024turretObj_00241675.GetComponent(typeof(BuildingMain))) as BuildingMain;
							if ((bool)_0024bm_00241665)
							{
								_0024tInfo_00241666 = ((TurretBuilding)_0024bm_00241665.GetComponent(typeof(TurretBuilding))) as TurretBuilding;
								if ((bool)_0024tInfo_00241666)
								{
									_0024bm_00241665.showSelector();
									_0024uid_00241667 = _0024tInfo_00241666.turretInfo.getUniqueId();
									_0024self__00241676.turretCurrentObject = GlobalUnitList.getTowerItemData(_0024uid_00241667);
									_0024self__00241676.turretCurrentInfo = _0024tInfo_00241666.turretInfo;
									_0024self__00241676.currentTurretFullCost = _0024tInfo_00241666.turretInfo.getFullCost();
									_0024self__00241676.currentTurretRepairCost = _0024tInfo_00241666.turretInfo.getRepairCost();
									_0024self__00241676.turretBuildSelected = false;
									_0024self__00241676.turretUpgradeSelected = true;
									_0024self__00241676.currentTurretObject = _0024turretObj_00241675;
									_0024self__00241676.turretObject = _0024bm_00241665;
									_0024self__00241676.turretBuildingObjectViewID = _0024tInfo_00241666.turretInfo.place.NSView.getViewID();
									App.pauseCamera();
									App.Hide3DPanel();
									_0024sellButton_00241668 = null;
									_0024gb_00241669 = null;
									_0024_0024iterator_00241154_00241674 = _0024self__00241676.panelUpgradesTurrets.GetComponentsInChildren(typeof(GateButton), includeInactive: true).GetEnumerator();
									while (_0024_0024iterator_00241154_00241674.MoveNext())
									{
										object obj = _0024_0024iterator_00241154_00241674.Current;
										if (!(obj is GateButton))
										{
											obj = RuntimeServices.Coerce(obj, typeof(GateButton));
										}
										_0024gb_00241669 = (GateButton)obj;
										if (_0024gb_00241669.index >= 0)
										{
											UnityEngine.Object.Destroy(_0024gb_00241669.gameObject);
										}
										else
										{
											_0024sellButton_00241668 = _0024gb_00241669;
										}
									}
									result = (YieldDefault(2) ? 1 : 0);
									break;
								}
							}
						}
					}
					goto case 1;
				case 2:
					_0024panelButton_00241670 = null;
					_0024towerData_00241671 = null;
					_0024ud_00241672 = null;
					_0024self__00241676.turretCurrentObject.updateNextNodes();
					for (_0024i_00241673 = 0; _0024i_00241673 < _0024self__00241676.turretCurrentObject.upgrade.nodes.Length; _0024i_00241673++)
					{
						_0024ud_00241672 = _0024self__00241676.turretCurrentObject.upgrade.nodes[_0024i_00241673] as UnitDataBranchItem;
						_0024towerData_00241671 = _0024ud_00241672.getTowerData();
						_0024panelButton_00241670 = (GameObject)UnityEngine.Object.Instantiate(Resources.Load("Interface/Prefabs/PanelButtonTower") as GameObject, Vector3.zero, Quaternion.identity);
						_0024panelButton_00241670.transform.parent = _0024self__00241676.panelUpgradesTurrets.transform;
						UnityEngine.Object.Destroy(((UIPanel)_0024panelButton_00241670.GetComponent(typeof(UIPanel))) as UIPanel);
						_0024panelButton_00241670.name = "Button" + _0024i_00241673;
						_0024gb_00241669 = ((GateButton)_0024panelButton_00241670.GetComponent(typeof(GateButton))) as GateButton;
						if ((bool)_0024gb_00241669)
						{
							(((ItemWindow)_0024gb_00241669.GetComponent(typeof(ItemWindow))) as ItemWindow).init();
							_0024gb_00241669.index = _0024i_00241673;
							_0024gb_00241669.init(_0024i_00241673, _0024ud_00241672);
							if (Tutorial.instance != null && _0024i_00241673 == 0)
							{
								_0024gb_00241669.buttons[0].ui.button.gameObject.tag = "TutorialTurretUpgrade1";
							}
							_0024gb_00241669.setCost(Skills.getValue(_0024self__00241676.playerId, "towers.upgrade.cost", _0024towerData_00241671.upgradeCost.wood) + Skills.getValue(_0024self__00241676.playerId, "towers.upgrade.cost", _0024self__00241676.currentTurretRepairCost));
							_0024gb_00241669.setIcon(_0024towerData_00241671.icon(_0024self__00241676.playerId));
							_0024gb_00241669.setTitle(Localization.instance.Get("Upgrade.towers.header"));
							_0024gb_00241669.setDescription(Localization.instance.Get("Upgrade.towers.text").Replace("##", _0024ud_00241672.title));
							_0024gb_00241669.setInactive();
						}
						_0024panelButton_00241670.transform.localPosition = Vector3.zero;
						_0024panelButton_00241670.transform.localRotation = Quaternion.identity;
						_0024panelButton_00241670.transform.localScale = Vector3.one;
					}
					_0024sellButton_00241668.init(-1, _0024self__00241676.turretCurrentObject);
					_0024sellButton_00241668.setCost(Skills.getValue(_0024self__00241676.playerId, "towers.upgrade.cost", _0024self__00241676.currentTurretFullCost) - Skills.getValue(_0024self__00241676.playerId, "towers.upgrade.cost", _0024self__00241676.currentTurretRepairCost));
					_0024sellButton_00241668.transform.localPosition = Vector3.zero;
					_0024sellButton_00241668.transform.localRotation = Quaternion.identity;
					_0024sellButton_00241668.transform.localScale = Vector3.one;
					_0024iw_00241664.playerMain = _0024self__00241676;
					_0024iw_00241664.reinit();
					result = (Yield(3, _0024self__00241676.StartCoroutine_Auto(_0024iw_00241664.hide(immediate: true))) ? 1 : 0);
					break;
				case 3:
					_0024self__00241676.StartCoroutine_Auto(_0024iw_00241664.show(_0024turretObj_00241675.transform));
					_0024sellButton_00241668.setActive();
					_0024self__00241676.turretUpgradeWindowUpdate();
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal GameObject _0024turretObj_00241677;

		internal PlayerMain _0024self__00241678;

		public _0024showTurretUpgradeWindow_00241663(GameObject turretObj, PlayerMain self_)
		{
			_0024turretObj_00241677 = turretObj;
			_0024self__00241678 = self_;
		}

		public override IEnumerator<Coroutine> GetEnumerator()
		{
			return new _0024(_0024turretObj_00241677, _0024self__00241678);
		}
	}

	public int playerId;

	public bool bot;

	public Transform resourcesPanel;

	public Transform mainObject;

	public Transform manaObject;

	public Transform unitsObject;

	public Transform panelTurrets;

	public Transform panelVillages;

	public Transform panelUpgradesTurrets;

	public Transform upgradesPanel;

	public Transform topPanel;

	public LinkerCastleIcon linkerCastleIcon;

	private UILabel manaLabel;

	private UILabel woodLabel;

	public Color color;

	public string playerUnitsLayerString;

	public string playerBuildingsLayerString;

	public LayerMask playerUnitsLayer;

	public LayerMask playerBuildingsLayer;

	public LayerMask playerUnitLayer;

	public LayerMask enemiesLayers;

	public bool reverse;

	public PlayerResources resources;

	public int manaMaxValue;

	public Material colorMaterial;

	public int productionGroupCounter;

	public Transform resourcesPanelContainer;

	public GameObject resourcesPanelNuts;

	public Transform trebuchetPlace;

	private ComputerBotMain computerBotMain;

	private BuildingMain buildingMain;

	private float closestUnitDistance;

	private float castlesDistance;

	private Vector3 toCastle;

	private UIFilledSprite trebuchetFilledSprite;

	private Dictionary<VillageMain.SpecialKey, float> villages;

	private int lastWoodValue;

	public bool trebuchetIconReloaded;

	public float trebuchetIconReloadTime;

	public float trebuchetIconValue;

	private bool turretUpgradeSelected;

	private bool turretBuildSelected;

	private bool chooseTurretProcessing;

	private TurretInfo turretInfo;

	private BuildingPlace currentTurretBuildingPlace;

	public NetworkSolutionViewID turretBuildingObjectViewID;

	private NetworkSolutionViewID villageBuildingObjectViewID;

	private bool villageBuildSelected;

	private bool hidingVillageWindow;

	public Vector3 villageBuildPosition;

	private LinkerVillageInfo linkerVillageWindow;

	private VillageMain linkerVillageCurrent;

	private bool hidingTurretWindow;

	private int sellCostWood;

	private bool sellingTower;

	private bool upgradingTower;

	public UnitDataBranchItem turretCurrentObject;

	public BuildingMain turretObject;

	public TurretInfo turretCurrentInfo;

	public GameObject currentTurretObject;

	public int currentTurretFullCost;

	public int currentTurretRepairCost;

	public PlayerMain()
	{
		playerUnitsLayerString = "Unit";
		playerBuildingsLayerString = "Building";
		closestUnitDistance = float.MaxValue;
		villages = new Dictionary<VillageMain.SpecialKey, float>();
		trebuchetIconReloadTime = 25f;
		trebuchetIconValue = 1f;
	}

	public virtual BuildingMain getBuildingMain()
	{
		return buildingMain;
	}

	public virtual void setBuildingMain(BuildingMain buildingMain)
	{
		this.buildingMain = buildingMain;
	}

	public virtual void OnEnable()
	{
		GlobalEventsExt.OnAchievementMake += OnAchievementMake;
		GlobalEventsExt.OnLoad += OnLoad;
	}

	public virtual void OnDisable()
	{
		GlobalEventsExt.OnAchievementMake -= OnAchievementMake;
		GlobalEventsExt.OnLoad -= OnLoad;
	}

	private void OnLoad()
	{
		trebuchetPlace = App.trebuchetPlace;
	}

	public virtual void OnPlayGame()
	{
		TweenPosition.Begin(resourcesPanelNuts, 0.5f, new Vector3(-440f, 100f, 0f));
	}

	public virtual void OnPauseGame()
	{
		TweenPosition.Begin(resourcesPanelNuts, 0.5f, new Vector3(-440f, -50f, 0f));
	}

	public virtual void updateTimer(float needTime)
	{
		if (!(buildingMain == null) && linkerCastleIcon != null)
		{
			float num = needTime - Time.time;
			if (!(num <= 0f))
			{
				linkerCastleIcon.setTimer(Misc.formatTime(num));
			}
			else
			{
				App.win();
			}
		}
	}

	public virtual void resetMinimapPoint()
	{
		if (!(buildingMain == null))
		{
			closestUnitDistance = float.MaxValue;
			updateMinimapPoint(buildingMain.transform.position);
		}
	}

	public virtual void updateMinimapPoint(Vector3 point)
	{
		if (!(buildingMain == null) && linkerCastleIcon != null)
		{
			float num = Misc.Vector3DistanceXZ(point, toCastle);
			if (!(num >= closestUnitDistance))
			{
				closestUnitDistance = num;
				linkerCastleIcon.setPoint(castlesDistance - Mathf.Sqrt(closestUnitDistance), castlesDistance);
			}
		}
	}

	public virtual void updateMinimap()
	{
		if (!(buildingMain == null) && linkerCastleIcon != null)
		{
			linkerCastleIcon.setText(buildingMain.castleUnitsMax - buildingMain.castleUnitsInside);
		}
	}

	public virtual void addVillage(VillageMain.SpecialKey key, float value)
	{
		if (!villages.ContainsKey(key))
		{
			villages.Add(key, value);
			GlobalEvents.OnVillageAdd();
		}
	}

	public virtual void removeVillage(VillageMain.SpecialKey key)
	{
		if (villages.ContainsKey(key))
		{
			villages.Remove(key);
		}
	}

	public virtual float getVillage(VillageMain.SpecialKey key)
	{
		float result;
		if (!villages.ContainsKey(key))
		{
			result = 0f;
		}
		else
		{
			float result2 = 0f;
			float.TryParse(villages[key].ToString(), out result2);
			result = result2;
		}
		return result;
	}

	public virtual void OnAchievementMake(string key)
	{
		if (!Players.isBot(playerId) && buildingMain.activeGUI && !App.isGameEnds())
		{
			AchievementConfigItem item = AchievementsConfig._achievements.getItem(key);
			if (item != null)
			{
				Window window = Windows.createWindow(Windows.Type.Achievement, new object[0]);
				window.setHeader(item.getTitle());
				window.setText(item.getDescription());
				window.setIcon(item.getIcon());
				window.show(3f);
			}
		}
	}

	public virtual void initOnPlay()
	{
		if (topPanel != null)
		{
			int i = 0;
			Component[] componentsInChildren = topPanel.GetComponentsInChildren(typeof(LinkerCastleIcon));
			for (int length = componentsInChildren.Length; i < length; i++)
			{
				if (((LinkerCastleIcon)componentsInChildren[i]).playerId == playerId)
				{
					linkerCastleIcon = (LinkerCastleIcon)componentsInChildren[i];
					break;
				}
			}
			castlesDistance = Vector3.Distance(Players.castle1.transform.position, Players.castle2.transform.position);
			if (playerId == 1)
			{
				toCastle = Players.castle2.transform.position;
			}
			else
			{
				toCastle = Players.castle1.transform.position;
			}
			updateMinimap();
		}
		if (!NetworkSolutionView.onlineMode && Players.levelTimerSeconds > 0 && linkerCastleIcon != null)
		{
			if (playerId == 1)
			{
				linkerCastleIcon.setCenter();
			}
			else
			{
				linkerCastleIcon.disable();
			}
		}
		if (buildingMain != null)
		{
			buildingMain.setTimeToWin(Time.time, Players.levelTimerSeconds);
		}
	}

	public virtual void init()
	{
		if (Players.isBot(playerId))
		{
			resources.bot = true;
		}
		resources.defaultLevel = PlayerInfo.getLevel();
		resources.start();
		int num = playerId;
		if (Players.isBot(playerId))
		{
			num = 1;
		}
		resources.woodMax = Skills.getValue(num, "resources.woodMax", 1000, SkillType.Plus);
		resources.manaMax = manaMaxValue;
		computerBotMain = ((ComputerBotMain)GetComponent(typeof(ComputerBotMain))) as ComputerBotMain;
		if ((bool)mainObject)
		{
			App.playerMain.OnPlayGame();
		}
		if ((bool)manaObject)
		{
			EmptyFlag2 emptyFlag = null;
			emptyFlag = (EmptyFlag2)resourcesPanel.GetComponentInChildren(typeof(EmptyFlag2));
			woodLabel = (UILabel)emptyFlag.GetComponent(typeof(UILabel));
			EventSendMessage eventSendMessage = null;
			IEnumerator enumerator = trebuchetPlace.GetComponentsInChildren(typeof(EventSendMessage)).GetEnumerator();
			while (enumerator.MoveNext())
			{
				object obj = enumerator.Current;
				if (!(obj is EventSendMessage))
				{
					obj = RuntimeServices.Coerce(obj, typeof(EventSendMessage));
				}
				eventSendMessage = (EventSendMessage)obj;
				eventSendMessage.receiver = gameObject;
			}
			IEnumerator enumerator2 = panelTurrets.GetComponentsInChildren(typeof(EventSendMessage)).GetEnumerator();
			while (enumerator2.MoveNext())
			{
				object obj2 = enumerator2.Current;
				if (!(obj2 is EventSendMessage))
				{
					obj2 = RuntimeServices.Coerce(obj2, typeof(EventSendMessage));
				}
				eventSendMessage = (EventSendMessage)obj2;
				eventSendMessage.receiver = gameObject;
			}
			IEnumerator enumerator3 = panelUpgradesTurrets.GetComponentsInChildren(typeof(EventSendMessage)).GetEnumerator();
			while (enumerator3.MoveNext())
			{
				object obj3 = enumerator3.Current;
				if (!(obj3 is EventSendMessage))
				{
					obj3 = RuntimeServices.Coerce(obj3, typeof(EventSendMessage));
				}
				eventSendMessage = (EventSendMessage)obj3;
				eventSendMessage.receiver = gameObject;
			}
			trebuchetFilledSprite = ((UIFilledSprite)manaObject.Find("Disabled").GetComponent(typeof(UIFilledSprite))) as UIFilledSprite;
		}
		trebuchetIconReloadTime = Skills.getValue(playerId, "trebuchet.reload.time", trebuchetIconReloadTime, SkillType.Minus);
	}

	public virtual void viewToCastle(GameObject button)
	{
		StorageInt storageInt = ((StorageInt)button.GetComponent(typeof(StorageInt))) as StorageInt;
		if ((bool)storageInt)
		{
			Players.cameraToCastle(storageInt.value);
		}
	}

	public virtual void Update()
	{
		if (woodLabel != null && lastWoodValue != resources.wood)
		{
			lastWoodValue = resources.wood;
			buildingMain.OnResourcesChange();
			woodLabel.text = resources.wood.ToString();
		}
		if (!(mainObject != null) || trebuchetIconReloaded)
		{
			return;
		}
		trebuchetIconValue -= Time.deltaTime / trebuchetIconReloadTime;
		if (trebuchetFilledSprite != null)
		{
			trebuchetFilledSprite.fillAmount = trebuchetIconValue;
		}
		if (trebuchetIconValue > 0f)
		{
			return;
		}
		trebuchetIconValue = 0f;
		trebuchetIconReloaded = true;
		if (manaObject != null)
		{
			UIButtonMessage uIButtonMessage = ((UIButtonMessage)manaObject.Find("Button").GetComponent(typeof(UIButtonMessage))) as UIButtonMessage;
			if (uIButtonMessage != null)
			{
				uIButtonMessage.Send();
			}
		}
	}

	public virtual void OnTrebuchetPlaceTouch(Vector3 point)
	{
		if (Players.waitTrebuchetTarget)
		{
			Players.waitTrebuchetTarget = false;
			fireTrebuchetWorld(point, Players.trebuchetSlotIndex);
		}
	}

	public virtual void trebuchetIconReload()
	{
		if (!Players.isBot(playerId))
		{
			Players.StopTrebuchet();
		}
		trebuchetIconValue = 1f;
		trebuchetIconReloaded = false;
		if (manaObject != null)
		{
			UIButtonMessage uIButtonMessage = ((UIButtonMessage)manaObject.Find("Disabled").GetComponent(typeof(UIButtonMessage))) as UIButtonMessage;
			if (uIButtonMessage != null)
			{
				uIButtonMessage.Send();
			}
		}
	}

	public virtual void fireTrebuchetWorld(Vector3 target, int trebuchetSlotIndex)
	{
		if (!trebuchetIconReloaded)
		{
			return;
		}
		if (buildingMain.trebuchet != null)
		{
			if (!Players.isBot(playerId))
			{
				GlobalEvents.OnTrebuchetFire(trebuchetSlotIndex);
			}
			buildingMain.trebuchet.targetVector = target;
			buildingMain.trebuchet.fire(trebuchetSlotIndex);
		}
		trebuchetIconReload();
	}

	public virtual void addMaxMana(int value)
	{
		resources.manaMax += value;
	}

	public virtual void removeMaxMana(int value)
	{
		resources.manaMax -= value;
	}

	private void buildTurret(NetworkSolutionViewID viewID, bool towerUpgrade)
	{
		GameObject gameObject = (GameObject)UnityEngine.Object.Instantiate(ObjectCache.getCache(turretInfo.prefabPath) as GameObject, turretInfo.objectPosition + new Vector3(0f, -15f, 0f), turretInfo.objectRotation);
		gameObject.name = "TurretPlayer" + playerId;
		gameObject.transform.parent = App.towersPanel;
		gameObject.layer = getBuildingsLayer();
		(((NetworkSolutionView)gameObject.GetComponent(typeof(NetworkSolutionView))) as NetworkSolutionView).setViewID(viewID);
		(((EventSendMessage)gameObject.GetComponent(typeof(EventSendMessage))) as EventSendMessage).receiver = this.gameObject;
		(((TurretBuilding)gameObject.GetComponent(typeof(TurretBuilding))) as TurretBuilding).initialize(getBuildingMain(), turretInfo, towerUpgrade);
		GlobalEvents.OnUnitBuild(playerId, turretInfo.buildingMain as UnitCommon);
		gameObject = null;
	}

	public virtual void chooseTurret(StorageBranch stBranch)
	{
		if (!chooseTurretProcessing)
		{
			chooseTurretProcessing = true;
			if (turretBuildSelected)
			{
				chooseTurret(stBranch.branchItem.getBranch(), stBranch.branchItem.getLevel());
			}
			if (turretUpgradeSelected)
			{
				StartCoroutine_Auto(upgradeTower(stBranch.branchItem));
			}
			hideTurretWindow();
			StartCoroutine(_chooseTurret());
		}
	}

	private IEnumerator _chooseTurret()
	{
		return new _0024_chooseTurret_00241617(this).GetEnumerator();
	}

	public virtual void chooseTurret(int towerBranch, int towerIndex)
	{
		TurretInfo tower = GlobalUnitList.getTower(towerBranch, towerIndex);
		PlayerResources cost = tower.cost;
		if (resources.canSpent(Skills.getValue(playerId, "towers.cost", cost)) && isTurretCanBuild())
		{
			resources.spent(Skills.getValue(playerId, "towers.cost", cost));
			GlobalEvents.OnResourcesSpent(playerId, Skills.getValue(playerId, "towers.cost", cost));
			GlobalEvents.OnGateBuild(playerId, tower);
			Players.buildTurretRPC(playerId, NSTargets.All, NS.allocateViewID(), turretBuildingObjectViewID, towerBranch, towerIndex, towerUpgrade: false);
		}
	}

	public virtual void buildTurretRPC(NetworkSolutionViewID newID, NetworkSolutionViewID viewID, int towerBranch, int towerIndex, bool towerUpgrade)
	{
		if (!RuntimeServices.EqualityOperator(turretCurrentInfo, null) && turretCurrentInfo.place != null && turretCurrentInfo.place.turretBuilding.working)
		{
			return;
		}
		NetworkSolutionView networkSolutionView = NetworkSolutionMain.Find(viewID) as NetworkSolutionView;
		turretInfo = new TurretInfo(GlobalUnitList.getTower(towerBranch, towerIndex), currentTurretFullCost);
		turretInfo.playerId = playerId;
		BuildingPlace buildingPlace = ((BuildingPlace)networkSolutionView.GetComponent(typeof(BuildingPlace))) as BuildingPlace;
		if (buildingPlace != null)
		{
			turretInfo.objectPosition = buildingPlace.transform.position;
			turretInfo.objectRotation = buildingPlace.transform.rotation;
			turretInfo.place = buildingPlace;
			turretInfo.villageMain = buildingPlace.villageMain;
		}
		else
		{
			VillageMain villageMain = ((VillageMain)networkSolutionView.GetComponent(typeof(VillageMain))) as VillageMain;
			if (villageMain != null && !RuntimeServices.EqualityOperator(villageMain.buildingPlaces, null))
			{
				IEnumerator enumerator = villageMain.buildingPlaces.GetEnumerator();
				while (enumerator.MoveNext())
				{
					object obj = enumerator.Current;
					if (!(obj is BuildingPlace))
					{
						obj = RuntimeServices.Coerce(obj, typeof(BuildingPlace));
					}
					buildingPlace = (BuildingPlace)obj;
					if (!RuntimeServices.EqualityOperator(viewID, null) && !RuntimeServices.EqualityOperator(buildingPlace.NSView.getViewID(), null) && buildingPlace.NSView.getViewID().id == viewID.id)
					{
						turretInfo.objectPosition = buildingPlace.transform.position;
						turretInfo.objectRotation = buildingPlace.transform.rotation;
						turretInfo.place = buildingPlace;
						turretInfo.villageMain = buildingPlace.villageMain;
						break;
					}
				}
			}
		}
		buildTurret(newID, towerUpgrade);
	}

	public virtual bool isTurretCanBuild()
	{
		NetworkSolutionView networkSolutionView = NetworkSolutionMain.Find(turretBuildingObjectViewID) as NetworkSolutionView;
		int result;
		if (networkSolutionView != null)
		{
			BuildingPlace buildingPlace = ((BuildingPlace)networkSolutionView.GetComponent(typeof(BuildingPlace))) as BuildingPlace;
			if (buildingPlace != null)
			{
				if (buildingPlace.canBuild(playerId))
				{
					result = 1;
					goto IL_010f;
				}
			}
			else
			{
				VillageMain villageMain = ((VillageMain)networkSolutionView.GetComponent(typeof(VillageMain))) as VillageMain;
				if (villageMain != null && !RuntimeServices.EqualityOperator(villageMain.buildingPlaces, null))
				{
					IEnumerator enumerator = villageMain.buildingPlaces.GetEnumerator();
					while (enumerator.MoveNext())
					{
						object obj = enumerator.Current;
						if (!(obj is BuildingPlace))
						{
							obj = RuntimeServices.Coerce(obj, typeof(BuildingPlace));
						}
						buildingPlace = (BuildingPlace)obj;
						if (!RuntimeServices.EqualityOperator(buildingPlace.NSView.getViewID(), turretBuildingObjectViewID) || !buildingPlace.canBuild(playerId))
						{
							continue;
						}
						goto IL_00fd;
					}
				}
			}
		}
		result = 0;
		goto IL_010f;
		IL_00fd:
		result = 1;
		goto IL_010f;
		IL_010f:
		return (byte)result != 0;
	}

	public virtual void villageBuildWindowUpdate()
	{
		if (!villageBuildSelected)
		{
			return;
		}
		GateButton gateButton = null;
		PlayerResources value = Skills.getValue(playerId, "units.cost", resources);
		BuildingUnit buildingUnit = null;
		UnitDataBranchItem unitDataBranchItem = null;
		IEnumerator enumerator = panelVillages.GetComponentsInChildren(typeof(GateButton), includeInactive: true).GetEnumerator();
		while (enumerator.MoveNext())
		{
			object obj = enumerator.Current;
			if (!(obj is GateButton))
			{
				obj = RuntimeServices.Coerce(obj, typeof(GateButton));
			}
			gateButton = (GateButton)obj;
			if (gateButton.index >= 0)
			{
				if (value.wood >= gateButton.getCost() && linkerVillageCurrent.playerId == playerId)
				{
					gateButton.setActive();
				}
				else
				{
					gateButton.setInactive();
				}
			}
		}
	}

	public virtual IEnumerator showVillageWindow(VillageMain villageMain)
	{
		return new _0024showVillageWindow_00241620(villageMain, this).GetEnumerator();
	}

	public virtual void updateVillageInfoUpdate(VillageMain villageMain)
	{
		if (!(linkerVillageWindow == null) && !(linkerVillageCurrent != villageMain))
		{
			linkerVillageWindow.setActiveUpgrade(villageMain.checkUpgradeVillage());
		}
	}

	public virtual void updateVillageInfo(VillageMain villageMain)
	{
		if (!(linkerVillageWindow == null) && !(linkerVillageCurrent != villageMain))
		{
			linkerVillageWindow.setUpgrade(villageMain.hasUpgrades());
			linkerVillageWindow.setActiveUpgrade(villageMain.checkUpgradeVillage());
			linkerVillageWindow.setIcon(villageMain.villageIconBig);
			linkerVillageWindow.setTitle(villageMain.title.Replace("##", villageMain.level.ToString()));
			linkerVillageWindow.setDescription(villageMain.text);
			linkerVillageWindow.setUpgradeTitle(Localization.instance.Get("Village.upgrade.button").Replace("##", villageMain.getUpgradeCost().ToString()));
			linkerVillageWindow.setUpgradeDescription(Localization.instance.Get("Village.upgrade.description").Replace("##", villageMain.getUpgradeValue(villageMain.level + 1).ToString()));
			linkerVillageWindow.OnEvent = new FwwBooCallable(new __PlayerMain_updateVillageInfo_0024callable30_0024816_64__(villageMain.upgradeVillage));
			linkerVillageWindow.onShow();
		}
	}

	public virtual IEnumerator hideVillageWindow()
	{
		return new _0024hideVillageWindow_00241633(this).GetEnumerator();
	}

	public virtual void hideTurretUpgradeWindow(GameObject obj)
	{
		if ((bool)panelTurrets && (bool)panelUpgradesTurrets && currentTurretObject == obj)
		{
			hideTurretWindow();
		}
	}

	public virtual void hideTurretWindow(BuildingPlace buildingPlace)
	{
		if ((bool)panelTurrets && (bool)panelUpgradesTurrets && !turretUpgradeSelected && RuntimeServices.EqualityOperator(turretBuildingObjectViewID, buildingPlace.NSView.getViewID()))
		{
			hideTurretWindow();
		}
	}

	public virtual void hideTurretWindow()
	{
		App.Show3DPanel();
		if (turretObject != null)
		{
			turretObject.hideSelector();
		}
		if ((bool)panelTurrets && (bool)panelUpgradesTurrets)
		{
			ItemsWindow itemsWindow = ((ItemsWindow)panelTurrets.GetComponent(typeof(ItemsWindow))) as ItemsWindow;
			ItemsWindow itemsWindow2 = ((ItemsWindow)panelUpgradesTurrets.GetComponent(typeof(ItemsWindow))) as ItemsWindow;
			if ((!turretBuildSelected || itemsWindow.canHide()) && (!turretUpgradeSelected || itemsWindow2.canHide()) && !App.isPaused() && !hidingTurretWindow)
			{
				hidingTurretWindow = true;
				StartCoroutine(_hideTurretWindow(itemsWindow, itemsWindow2));
			}
		}
	}

	private IEnumerator _hideTurretWindow(ItemsWindow iw, ItemsWindow iwUpgrade)
	{
		return new _0024_hideTurretWindow_00241637(iw, iwUpgrade, this).GetEnumerator();
	}

	public virtual IEnumerator showTurretWindow(BuildingPlace buildingPlace)
	{
		return new _0024showTurretWindow_00241644(buildingPlace, this).GetEnumerator();
	}

	public virtual void sellTower()
	{
		if (!sellingTower)
		{
			sellingTower = true;
			if ((bool)turretObject)
			{
				PlayerResources playerResources = new PlayerResources();
				playerResources.defaultWood = sellCostWood;
				resources.mining(playerResources);
				turretObject.destroy();
			}
			hideTurretWindow();
			StartCoroutine(_sellTower());
		}
	}

	private IEnumerator _sellTower()
	{
		return new _0024_sellTower_00241650(this).GetEnumerator();
	}

	public virtual IEnumerator upgradeTower(UnitDataBranchItem turretUpgradeObject)
	{
		return new _0024upgradeTower_00241653(turretUpgradeObject, this).GetEnumerator();
	}

	public virtual void turretBuildWindowUpdate()
	{
		if (!turretBuildSelected)
		{
			return;
		}
		int num = 0;
		for (num = 0; num < buildingMain.buildingTowers.Length; num++)
		{
			buildingMain.buildingTowers[num].setUiIndex(num);
			if (!buildingMain.checkTowerEnabled(buildingMain.buildingTowers[num]))
			{
				buildingMain.spriteTowersButtons[num].setInactive();
			}
			else
			{
				buildingMain.spriteTowersButtons[num].setActive();
			}
		}
	}

	public virtual void turretUpgradeWindowUpdate()
	{
		if (!turretUpgradeSelected)
		{
			return;
		}
		GateButton gateButton = null;
		PlayerResources playerResources = resources;
		TurretInfo turretInfo = null;
		UnitDataBranchItem unitDataBranchItem = null;
		bool flag = turretCurrentObject.canUpgrade(UnitDataBranchType.Tower, null);
		IEnumerator enumerator = panelUpgradesTurrets.GetComponentsInChildren(typeof(GateButton), includeInactive: true).GetEnumerator();
		while (enumerator.MoveNext())
		{
			object obj = enumerator.Current;
			if (!(obj is GateButton))
			{
				obj = RuntimeServices.Coerce(obj, typeof(GateButton));
			}
			gateButton = (GateButton)obj;
			if (!(gateButton != null))
			{
				continue;
			}
			if (gateButton.index >= 0)
			{
				if (turretCurrentObject != null && !RuntimeServices.EqualityOperator(turretCurrentObject.upgrade, null) && turretCurrentObject.upgrade.nodes.Length > gateButton.index)
				{
					unitDataBranchItem = turretCurrentObject.upgrade.nodes[gateButton.index] as UnitDataBranchItem;
					turretInfo = unitDataBranchItem.getTowerData();
					gateButton.setCost(Skills.getValue(playerId, "towers.upgrade.cost", turretInfo.upgradeCost.wood) + Skills.getValue(playerId, "towers.upgrade.cost", turretCurrentInfo.getRepairCost()));
				}
			}
			else
			{
				turretInfo = turretCurrentInfo;
				sellCostWood = Skills.getValue(playerId, "towers.upgrade.cost", turretInfo.getFullCost()) - Skills.getValue(playerId, "towers.upgrade.cost", turretInfo.getRepairCost());
				gateButton.setCost(sellCostWood);
			}
			if (gateButton.index >= 0)
			{
				if (flag && playerResources.wood >= gateButton.getCost())
				{
					gateButton.setActive();
				}
				else
				{
					gateButton.setInactive();
				}
			}
			if (!flag)
			{
				gateButton.lockBuild();
			}
			else
			{
				gateButton.unlockBuild();
			}
		}
	}

	public virtual IEnumerator showTurretUpgradeWindow(GameObject turretObj)
	{
		return new _0024showTurretUpgradeWindow_00241663(turretObj, this).GetEnumerator();
	}

	public virtual LayerMask getUnitsLayerList()
	{
		return playerUnitsLayer;
	}

	public virtual LayerMask getUnitsLayer()
	{
		return LayerMask.NameToLayer(playerUnitsLayerString);
	}

	public virtual LayerMask getBuildingsLayer()
	{
		return LayerMask.NameToLayer(playerBuildingsLayerString);
	}

	public virtual LayerMask getUnitLayer()
	{
		return playerUnitLayer;
	}

	public virtual LayerMask getEnemiesLayer()
	{
		return enemiesLayers;
	}

	public virtual Material getColorMaterial()
	{
		return colorMaterial;
	}

	public virtual bool getReverse()
	{
		return reverse;
	}

	public virtual Color getColor()
	{
		return color;
	}
}
