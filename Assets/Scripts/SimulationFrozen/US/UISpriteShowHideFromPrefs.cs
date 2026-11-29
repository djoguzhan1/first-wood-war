using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using UnityEngine;

[Serializable]
public class UISpriteShowHideFromPrefs : MonoBehaviourExtHalf
{
	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024replace_00241937 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			internal Color _0024color_00241938;

			internal int _0024val_00241939;

			internal UISpriteShowHideFromPrefs _0024self__00241940;

			public _0024(UISpriteShowHideFromPrefs self_)
			{
				_0024self__00241940 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					_0024color_00241938 = Color.white;
					_0024val_00241939 = PlayerPrefsExt.GetInt(_0024self__00241940.key, 0);
					if (_0024val_00241939 > 0)
					{
						if (!_0024self__00241940.uiSprite.enabled)
						{
							_0024self__00241940.uiSprite.enabled = true;
							if (_0024self__00241940.softShowHide)
							{
								_0024color_00241938.a = 1f;
								TweenColor.Begin(_0024self__00241940.gameObject, 0.5f, _0024color_00241938);
							}
						}
						goto case 1;
					}
					if (_0024self__00241940.uiSprite.enabled)
					{
						if (_0024self__00241940.softShowHide)
						{
							_0024color_00241938.a = 0f;
							TweenColor.Begin(_0024self__00241940.gameObject, 0.5f, _0024color_00241938);
							result = (Yield(2, new WaitForSeconds(0.7f)) ? 1 : 0);
							break;
						}
						goto case 2;
					}
					goto IL_0124;
				case 2:
					_0024self__00241940.uiSprite.enabled = false;
					goto IL_0124;
				case 1:
					{
						result = 0;
						break;
					}
					IL_0124:
					YieldDefault(1);
					goto case 1;
				}
				return (byte)result != 0;
			}
		}

		internal UISpriteShowHideFromPrefs _0024self__00241941;

		public _0024replace_00241937(UISpriteShowHideFromPrefs self_)
		{
			_0024self__00241941 = self_;
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			return new _0024(_0024self__00241941);
		}
	}

	public string key;

	private UISprite uiSprite;

	public bool softShowHide;

	public UISpriteShowHideFromPrefs()
	{
		key = string.Empty;
	}

	private IEnumerator replace()
	{
		return new _0024replace_00241937(this).GetEnumerator();
	}

	public virtual void Start()
	{
		uiSprite = ((UISprite)GetComponent(typeof(UISprite))) as UISprite;
	}

	public override void UpdateHalf()
	{
		StartCoroutine_Auto(replace());
	}
}
