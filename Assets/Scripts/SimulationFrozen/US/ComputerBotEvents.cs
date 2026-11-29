using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using Boo.Lang.Runtime;
using CompilerGenerated;
using UnityEngine;
using UnityScript.Lang;

[Serializable]
public class ComputerBotEvents : ComputerBot
{
	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024refreshUnitsList_00241519 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			internal int _0024iteration_00241520;

			internal UnitCommon _0024item_00241521;

			internal UnitMain _0024unit_00241522;

			internal BuildingMain _0024tower_00241523;

			internal System.Collections.Generic.List<UnitCommon> _0024list_00241524;

			internal System.Collections.Generic.List<UnitMain> _0024myUnits_00241525;

			internal System.Collections.Generic.List<UnitMain> _0024enemyUnits_00241526;

			internal System.Collections.Generic.List<BuildingMain> _0024enemyTowers_00241527;

			internal IEnumerator _0024_0024iterator_0024174_00241528;

			internal ComputerBotEvents _0024self__00241529;

			public _0024(ComputerBotEvents self_)
			{
				_0024self__00241529 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					_0024self__00241529.refreshListIteration++;
					_0024iteration_00241520 = _0024self__00241529.refreshListIteration;
					result = (Yield(2, new WaitForSeconds(2f)) ? 1 : 0);
					break;
				case 2:
					if (_0024iteration_00241520 == _0024self__00241529.refreshListIteration)
					{
						_0024item_00241521 = null;
						_0024unit_00241522 = null;
						_0024tower_00241523 = null;
						_0024list_00241524 = App.unitsList;
						_0024myUnits_00241525 = new System.Collections.Generic.List<UnitMain>();
						_0024enemyUnits_00241526 = new System.Collections.Generic.List<UnitMain>();
						_0024enemyTowers_00241527 = new System.Collections.Generic.List<BuildingMain>();
						_0024_0024iterator_0024174_00241528 = UnityRuntimeServices.GetEnumerator(_0024list_00241524);
						while (_0024_0024iterator_0024174_00241528.MoveNext())
						{
							object obj = _0024_0024iterator_0024174_00241528.Current;
							if (!(obj is UnitCommon))
							{
								obj = RuntimeServices.Coerce(obj, typeof(UnitCommon));
							}
							_0024item_00241521 = (UnitCommon)obj;
							_0024unit_00241522 = _0024item_00241521 as UnitMain;
							UnityRuntimeServices.Update(_0024_0024iterator_0024174_00241528, _0024item_00241521);
							if (_0024unit_00241522 != null)
							{
								if (_0024unit_00241522.playerId == _0024self__00241529.playerId)
								{
									if (!_0024unit_00241522.worker)
									{
										_0024myUnits_00241525.Add(_0024unit_00241522);
									}
								}
								else
								{
									_0024enemyUnits_00241526.Add(_0024unit_00241522);
								}
							}
							_0024tower_00241523 = _0024item_00241521 as BuildingMain;
							UnityRuntimeServices.Update(_0024_0024iterator_0024174_00241528, _0024item_00241521);
							if (_0024tower_00241523 != null && _0024tower_00241523.playerId != _0024self__00241529.playerId)
							{
								_0024enemyTowers_00241527.Add(_0024tower_00241523);
							}
						}
						_0024self__00241529.myUnits = _0024myUnits_00241525;
						_0024self__00241529.enemyUnits = _0024enemyUnits_00241526;
						_0024self__00241529.enemyTowers = _0024enemyTowers_00241527;
						_0024self__00241529.refreshInstances();
						YieldDefault(1);
					}
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal ComputerBotEvents _0024self__00241530;

		public _0024refreshUnitsList_00241519(ComputerBotEvents self_)
		{
			_0024self__00241530 = self_;
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			return new _0024(_0024self__00241530);
		}
	}

	public ComputerBot[] instances;

	private int refreshListIteration;

	public virtual void OnEnable()
	{
		GlobalEventsExt.OnUnitBuild += _0024adaptor_0024__App_OnEnable_0024callable22_0024175_53___0024OnUnitBuildEventHandler_00240.Adapt(OnUnitBuild);
		GlobalEventsExt.OnUnitDie += _0024adaptor_0024__App_OnEnable_0024callable24_0024176_51___0024OnUnitDieEventHandler_00241.Adapt(OnUnitDie);
	}

	public virtual void OnDisable()
	{
		GlobalEventsExt.OnUnitBuild -= _0024adaptor_0024__App_OnEnable_0024callable22_0024175_53___0024OnUnitBuildEventHandler_00240.Adapt(OnUnitBuild);
		GlobalEventsExt.OnUnitDie -= _0024adaptor_0024__App_OnEnable_0024callable24_0024176_51___0024OnUnitDieEventHandler_00241.Adapt(OnUnitDie);
	}

	public virtual void OnUnitDie(int playerId, int killerId, UnitCommon unitCommon)
	{
		if (playerMain != null && Players.isBot(base.playerId))
		{
			StartCoroutine(refreshUnitsList(playerId));
		}
	}

	public virtual void OnUnitBuild(int playerId, UnitCommon unitCommon)
	{
		if (playerMain != null && !Players.isBot(playerId) && Players.isBot(base.playerId))
		{
			StartCoroutine(refreshUnitsList(playerId));
		}
	}

	private void refreshInstances()
	{
		int i = 0;
		ComputerBot[] array = instances;
		for (int length = array.Length; i < length; i++)
		{
			array[i].myUnits = myUnits;
			array[i].enemyUnits = enemyUnits;
			array[i].enemyTowers = enemyTowers;
		}
	}

	private IEnumerator refreshUnitsList(int playerId)
	{
		return new _0024refreshUnitsList_00241519(this).GetEnumerator();
	}
}
