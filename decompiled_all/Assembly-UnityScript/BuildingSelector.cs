using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using UnityEngine;

[Serializable]
public class BuildingSelector : MonoBehaviourExt
{
	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024destroyYield_00241476 : GenericGenerator<Coroutine>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<Coroutine>, IEnumerator
		{
			internal BuildingSelector _0024self__00241477;

			public _0024(BuildingSelector self_)
			{
				_0024self__00241477 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					result = (Yield(2, _0024self__00241477.StartCoroutine_Auto(_0024self__00241477.hideYield())) ? 1 : 0);
					break;
				case 2:
					UnityEngine.Object.Destroy(_0024self__00241477.selector);
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal BuildingSelector _0024self__00241478;

		public _0024destroyYield_00241476(BuildingSelector self_)
		{
			_0024self__00241478 = self_;
		}

		public override IEnumerator<Coroutine> GetEnumerator()
		{
			return new _0024(_0024self__00241478);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024hideYield_00241479 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			internal BuildingSelector _0024self__00241480;

			public _0024(BuildingSelector self_)
			{
				_0024self__00241480 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					TweenAlpha.Begin(_0024self__00241480.selector, 0.5f, _0024self__00241480.fromAlpha);
					result = (Yield(2, new WaitForSeconds(0.5f)) ? 1 : 0);
					break;
				case 2:
					if (_0024self__00241480.selector != null)
					{
						_0024self__00241480.selector.SetActive(value: false);
					}
					_0024self__00241480.hiding = false;
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal BuildingSelector _0024self__00241481;

		public _0024hideYield_00241479(BuildingSelector self_)
		{
			_0024self__00241481 = self_;
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			return new _0024(_0024self__00241481);
		}
	}

	public GameObject selector;

	public UIPanel panel;

	private float toAlpha;

	private float fromAlpha;

	private bool hiding;

	public BuildingSelector()
	{
		toAlpha = 0.5f;
	}

	public virtual void init()
	{
		if (panel == null)
		{
			panel = ((UIPanel)selector.GetComponent(typeof(UIPanel))) as UIPanel;
		}
		panel.alpha = fromAlpha;
		selector.SetActive(value: false);
	}

	public virtual void destroy()
	{
		selector.SetActive(value: true);
		StartCoroutine(destroyYield());
	}

	private IEnumerator destroyYield()
	{
		return new _0024destroyYield_00241476(this).GetEnumerator();
	}

	public virtual void show()
	{
		TweenAlpha.Begin(selector, 0.3f, toAlpha);
	}

	public virtual void hide()
	{
		hide(imm: false);
	}

	public virtual void hide(bool imm)
	{
		if (hiding)
		{
			return;
		}
		hiding = true;
		if (!imm)
		{
			if (gameObject.activeInHierarchy)
			{
				StartCoroutine(hideYield());
			}
			return;
		}
		if (selector != null)
		{
			selector.SetActive(value: false);
		}
		if (panel != null)
		{
			panel.alpha = fromAlpha;
		}
		hiding = false;
	}

	private IEnumerator hideYield()
	{
		return new _0024hideYield_00241479(this).GetEnumerator();
	}
}
