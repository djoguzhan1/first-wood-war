using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using UnityEngine;

[Serializable]
public class UpgradesSpecialShop : MonoBehaviourExt
{
	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024OnShow_00242077 : GenericGenerator<object>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<object>, IEnumerator
		{
			internal Transform _0024tr_00242078;

			internal GameObject _0024go_00242079;

			internal UpgradesSpecialItem _0024item_00242080;

			internal int _0024j_00242081;

			internal SpecialItemConfig[] _0024items_00242082;

			internal SpecialItemConfig _0024i_00242083;

			internal int _0024_0024804_00242084;

			internal Component[] _0024_0024805_00242085;

			internal int _0024_0024806_00242086;

			internal int _0024_0024808_00242087;

			internal SpecialItemConfig[] _0024_0024809_00242088;

			internal int _0024_0024810_00242089;

			internal float _0024_00241084_00242090;

			internal Vector3 _0024_00241085_00242091;

			internal UpgradesSpecialShop _0024self__00242092;

			public _0024(UpgradesSpecialShop self_)
			{
				_0024self__00242092 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					_0024_0024804_00242084 = 0;
					_0024_0024805_00242085 = _0024self__00242092.GetComponentsInChildren(typeof(Transform), includeInactive: true);
					for (_0024_0024806_00242086 = _0024_0024805_00242085.Length; _0024_0024804_00242084 < _0024_0024806_00242086; _0024_0024804_00242084++)
					{
						if (((Transform)_0024_0024805_00242085[_0024_0024804_00242084]).parent == _0024self__00242092.transform)
						{
							UnityEngine.Object.Destroy(((Transform)_0024_0024805_00242085[_0024_0024804_00242084]).gameObject);
						}
					}
					result = (YieldDefault(2) ? 1 : 0);
					break;
				case 2:
					_0024go_00242079 = null;
					_0024item_00242080 = null;
					_0024j_00242081 = 0;
					_0024items_00242082 = SpecialConfig.getItems(UpgradesSpecial.currentUnit, UpgradesSpecial.currentUnitSpecial);
					_0024_0024808_00242087 = 0;
					_0024_0024809_00242088 = _0024items_00242082;
					for (_0024_0024810_00242089 = _0024_0024809_00242088.Length; _0024_0024808_00242087 < _0024_0024810_00242089; _0024_0024808_00242087++)
					{
						_0024j_00242081++;
						_0024go_00242079 = ((GameObject)UnityEngine.Object.Instantiate(Resources.Load("Prefabs/UI/Upgrades/SpecialItemShop") as GameObject)) as GameObject;
						_0024go_00242079.transform.parent = _0024self__00242092.transform;
						_0024go_00242079.transform.localScale = Vector3.one;
						float num = (_0024_00241084_00242090 = 0f);
						Vector3 vector = (_0024_00241085_00242091 = _0024go_00242079.transform.localPosition);
						float num2 = (_0024_00241085_00242091.z = _0024_00241084_00242090);
						Vector3 vector2 = (_0024go_00242079.transform.localPosition = _0024_00241085_00242091);
						_0024go_00242079.name = _0024_0024809_00242088[_0024_0024808_00242087].icon;
						_0024item_00242080 = ((UpgradesSpecialItem)_0024go_00242079.GetComponent(typeof(UpgradesSpecialItem))) as UpgradesSpecialItem;
						_0024item_00242080.setIcon(_0024_0024809_00242088[_0024_0024808_00242087].icon);
						_0024item_00242080.setHeader(_0024_0024809_00242088[_0024_0024808_00242087].title);
						_0024item_00242080.setText(_0024_0024809_00242088[_0024_0024808_00242087].text);
						_0024item_00242080.setCost(_0024_0024809_00242088[_0024_0024808_00242087].cost.gold);
						_0024item_00242080.item = _0024_0024809_00242088[_0024_0024808_00242087];
						_0024item_00242080.shop = _0024self__00242092;
						_0024item_00242080 = null;
						_0024go_00242079 = null;
					}
					_0024self__00242092.uiTable.Start();
					result = (YieldDefault(3) ? 1 : 0);
					break;
				case 3:
					NGUITools.AddWidgetCollider(_0024self__00242092.gameObject);
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal UpgradesSpecialShop _0024self__00242093;

		public _0024OnShow_00242077(UpgradesSpecialShop self_)
		{
			_0024self__00242093 = self_;
		}

		public override IEnumerator<object> GetEnumerator()
		{
			return new _0024(_0024self__00242093);
		}
	}

	public Window window;

	public UITable uiTable;

	public virtual IEnumerator OnShow()
	{
		return new _0024OnShow_00242077(this).GetEnumerator();
	}

	public virtual void buyItem(UpgradesSpecialItem item)
	{
		window.OnEvent.Call(new object[1] { item });
	}
}
