using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using Boo.Lang.Runtime;
using UnityEngine;

[Serializable]
public class LevelComputerUnits : MonoBehaviourExt
{
	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024updateItems_00241230 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			internal int _0024levelId_00241231;

			internal int _0024levelDif_00241232;

			internal StorageUnit _0024recommendedUnit_00241233;

			internal HeroSales _0024hSales_00241234;

			internal int _0024_iteration_00241235;

			internal Transform _0024tr_00241236;

			internal MapItem _0024mapItem_00241237;

			internal StorageUnit[] _0024units_00241238;

			internal GameObject _0024go_00241239;

			internal UISprite _0024icon_00241240;

			internal int _0024j_00241241;

			internal StorageUnit _0024i_00241242;

			internal GameObject _0024_go_00241243;

			internal int _0024_0024220_00241244;

			internal Component[] _0024_0024221_00241245;

			internal int _0024_0024222_00241246;

			internal int _0024_0024224_00241247;

			internal StorageUnit[] _0024_0024225_00241248;

			internal int _0024_0024226_00241249;

			internal float _0024_0024864_00241250;

			internal Vector3 _0024_0024865_00241251;

			internal LevelComputerUnits _0024self__00241252;

			public _0024(LevelComputerUnits self_)
			{
				_0024self__00241252 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					_0024levelId_00241231 = PlayerPrefsExt.GetInt("SelectedLevel", 0);
					_0024levelDif_00241232 = PlayerPrefsExt.GetInt("LevelDifficulty", 0);
					if (Skills.getPlayTime(_0024levelId_00241231, _0024levelDif_00241232) == 0)
					{
						_0024recommendedUnit_00241233 = HeroMap.SearchUnit(_0024levelId_00241231, _0024levelDif_00241232);
						if (!RuntimeServices.EqualityOperator(_0024recommendedUnit_00241233, null))
						{
							if (_0024self__00241252.rUnitWin != null)
							{
								_0024self__00241252.rUnitWin.hide();
							}
							_0024self__00241252.rUnitWin = Windows.createWindow(Windows.Type.HeroSalesUnit, new object[0]);
							_0024hSales_00241234 = ((HeroSales)_0024self__00241252.rUnitWin.GetComponent(typeof(HeroSales))) as HeroSales;
							_0024hSales_00241234.ShowUnit(_0024recommendedUnit_00241233);
							_0024self__00241252.rUnitWin.lockBackground();
							_0024self__00241252.rUnitWin.setBackgroundInactive();
							_0024self__00241252.rUnitWin.show();
							_0024hSales_00241234 = null;
							_0024recommendedUnit_00241233 = null;
						}
					}
					TweenPosition.Begin(_0024self__00241252.slider.gameObject, 0.2f, _0024self__00241252.closedVector);
					_0024self__00241252.iteration++;
					_0024_iteration_00241235 = _0024self__00241252.iteration;
					result = (Yield(2, new WaitForSeconds(0.5f)) ? 1 : 0);
					break;
				case 2:
					if (_0024self__00241252.iteration != _0024_iteration_00241235)
					{
						goto case 1;
					}
					_0024_0024220_00241244 = 0;
					_0024_0024221_00241245 = _0024self__00241252.transform.GetComponentsInChildren(typeof(Transform), includeInactive: true);
					for (_0024_0024222_00241246 = _0024_0024221_00241245.Length; _0024_0024220_00241244 < _0024_0024222_00241246; _0024_0024220_00241244++)
					{
						if (((Transform)_0024_0024221_00241245[_0024_0024220_00241244]).parent == _0024self__00241252.transform)
						{
							UnityEngine.Object.Destroy(((Transform)_0024_0024221_00241245[_0024_0024220_00241244]).gameObject);
						}
					}
					result = (YieldDefault(3) ? 1 : 0);
					break;
				case 3:
					_0024mapItem_00241237 = Maps.getMapInfo(_0024levelId_00241231);
					_0024units_00241238 = null;
					if (_0024levelDif_00241232 == 0)
					{
						_0024units_00241238 = _0024mapItem_00241237.bot.easy.getUnits();
					}
					if (_0024levelDif_00241232 == 1)
					{
						_0024units_00241238 = _0024mapItem_00241237.bot.normal.getUnits();
					}
					if (_0024levelDif_00241232 == 2)
					{
						_0024units_00241238 = _0024mapItem_00241237.bot.hard.getUnits();
					}
					if (_0024levelDif_00241232 == 3)
					{
						_0024units_00241238 = _0024mapItem_00241237.bot.nightMare.getUnits();
					}
					_0024go_00241239 = null;
					_0024icon_00241240 = null;
					_0024j_00241241 = 0;
					_0024_0024224_00241247 = 0;
					_0024_0024225_00241248 = _0024units_00241238;
					for (_0024_0024226_00241249 = _0024_0024225_00241248.Length; _0024_0024224_00241247 < _0024_0024226_00241249; _0024_0024224_00241247++)
					{
						_0024j_00241241++;
						_0024_go_00241243 = Resources.Load("Prefabs/UI/UnitsIcons/" + _0024_0024225_00241248[_0024_0024224_00241247].type.ToString()) as GameObject;
						if (!(_0024_go_00241243 == null))
						{
							_0024go_00241239 = ((GameObject)UnityEngine.Object.Instantiate(_0024_go_00241243)) as GameObject;
							if (!(_0024go_00241239 == null))
							{
								_0024go_00241239.transform.parent = _0024self__00241252.transform;
								_0024go_00241239.transform.localScale = Vector3.one;
								float num = (_0024_0024864_00241250 = 0f);
								Vector3 vector = (_0024_0024865_00241251 = _0024go_00241239.transform.localPosition);
								float num2 = (_0024_0024865_00241251.z = _0024_0024864_00241250);
								Vector3 vector2 = (_0024go_00241239.transform.localPosition = _0024_0024865_00241251);
								_0024go_00241239.name = _0024_0024225_00241248[_0024_0024224_00241247].type.ToString() + _0024j_00241241.ToString("00");
								_0024icon_00241240 = ((UISprite)_0024go_00241239.GetComponentInChildren(typeof(UISprite))) as UISprite;
								if (_0024icon_00241240 != null)
								{
									_0024icon_00241240.spriteName = GlobalUnitList.getUnitIcon(_0024_0024225_00241248[_0024_0024224_00241247]);
								}
								_0024icon_00241240 = null;
								_0024go_00241239 = null;
							}
						}
					}
					_0024self__00241252.table.Start();
					TweenPosition.Begin(_0024self__00241252.slider.gameObject, 0.2f, _0024self__00241252.openedVector);
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal LevelComputerUnits _0024self__00241253;

		public _0024updateItems_00241230(LevelComputerUnits self_)
		{
			_0024self__00241253 = self_;
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			return new _0024(_0024self__00241253);
		}
	}

	public UITable table;

	public Transform slider;

	public Vector3 closedVector;

	public Vector3 openedVector;

	private Window rUnitWin;

	private int iteration;

	public virtual void Awake()
	{
		OnShow();
	}

	public virtual void onEvent(GameObject obj)
	{
		StartCoroutine_Auto(updateItems());
	}

	public virtual void OnShow()
	{
		slider.localPosition = closedVector;
	}

	public virtual void OnHide()
	{
		TweenPosition.Begin(slider.gameObject, 0.2f, closedVector);
	}

	private IEnumerator updateItems()
	{
		return new _0024updateItems_00241230(this).GetEnumerator();
	}
}
