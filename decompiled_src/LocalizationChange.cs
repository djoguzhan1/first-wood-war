using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using UnityEngine;

[Serializable]
public class LocalizationChange : IgnoreTime
{
	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024ChooseLanguage_00242094 : GenericGenerator<Coroutine>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<Coroutine>, IEnumerator
		{
			internal float _0024lastTimeScale_00242095;

			internal LocalizationChange _0024self__00242096;

			public _0024(LocalizationChange self_)
			{
				_0024self__00242096 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if (!NetworkSolutionView.onlineMode)
					{
						_0024lastTimeScale_00242095 = Time.timeScale;
						Transition.play(TransitionStyle.Fade, 1f, autoDestruct: true);
						result = (Yield(2, _0024self__00242096.StartCoroutine_Auto(_0024self__00242096.WaitForSecondsIgnore(0.5f))) ? 1 : 0);
						break;
					}
					goto IL_0124;
				case 2:
					Localization.instance.currentLanguage = _0024self__00242096.language;
					Localization.instance.currentLanguagePostfix = _0024self__00242096.languagePostfix;
					PlayerPrefs.Save();
					_0024self__00242096.checkEnable();
					if (App.inGame)
					{
						result = (Yield(3, _0024self__00242096.StartCoroutine_Auto(_0024self__00242096.WaitForSecondsIgnore(0.5f))) ? 1 : 0);
						break;
					}
					goto case 3;
				case 3:
					Time.timeScale = _0024lastTimeScale_00242095;
					PlayerPrefs.SetString("LastLanguage", _0024self__00242096.language);
					PlayerPrefs.SetString("LastLanguagePrefix", _0024self__00242096.languagePostfix);
					_0024self__00242096.langWin.hide();
					if (!App.inGame)
					{
						MainLoader.restartGame();
					}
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

		internal LocalizationChange _0024self__00242097;

		public _0024ChooseLanguage_00242094(LocalizationChange self_)
		{
			_0024self__00242097 = self_;
		}

		public override IEnumerator<Coroutine> GetEnumerator()
		{
			return new _0024(_0024self__00242097);
		}
	}

	public string language;

	public string languagePostfix;

	public Window langWin;

	public bool alwaysEnabled;

	public LocalizationChange()
	{
		language = string.Empty;
		languagePostfix = string.Empty;
	}

	public virtual void Start()
	{
		checkEnable();
	}

	public virtual void OnEnable()
	{
		checkEnable();
	}

	private void checkEnable()
	{
		if (alwaysEnabled)
		{
			enable();
		}
		else if (Localization.instance.currentLanguage == language && (Localization.instance.currentLanguagePostfix == languagePostfix || string.IsNullOrEmpty(Localization.instance.currentLanguagePostfix)))
		{
			disable();
		}
		else
		{
			enable();
		}
	}

	private void enable()
	{
		(((BoxCollider)GetComponent(typeof(BoxCollider))) as BoxCollider).enabled = true;
		UIButton uIButton = ((UIButton)GetComponent(typeof(UIButton))) as UIButton;
		(((UIWidget)uIButton.tweenTarget.GetComponent(typeof(UIWidget))) as UIWidget).color = Color.white;
	}

	private void disable()
	{
		(((BoxCollider)GetComponent(typeof(BoxCollider))) as BoxCollider).enabled = false;
		UIButton uIButton = ((UIButton)GetComponent(typeof(UIButton))) as UIButton;
		(((UIWidget)uIButton.tweenTarget.GetComponent(typeof(UIWidget))) as UIWidget).color = uIButton.disabledColor;
	}

	public virtual IEnumerator ChooseLanguage()
	{
		return new _0024ChooseLanguage_00242094(this).GetEnumerator();
	}
}
