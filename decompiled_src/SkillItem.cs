using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using MEService;
using UnityEngine;

[Serializable]
public class SkillItem : MonoBehaviourExt
{
	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024showEffectView_00241319 : GenericGenerator<object>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<object>, IEnumerator
		{
			internal GameObject _0024eff_00241320;

			internal Transform _0024effParticle_00241321;

			internal float _0024timer_00241322;

			internal SkillItem _0024self__00241323;

			public _0024(SkillItem self_)
			{
				_0024self__00241323 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					_0024eff_00241320 = ((GameObject)UnityEngine.Object.Instantiate(Resources.Load("Prefabs/UI/SkillsUpgradeView") as GameObject)) as GameObject;
					_0024eff_00241320.transform.parent = _0024self__00241323.transform;
					_0024eff_00241320.transform.localPosition = Vector3.zero;
					_0024eff_00241320.transform.localScale = Vector3.one;
					_0024effParticle_00241321 = _0024eff_00241320.transform.Find("Effect");
					_0024effParticle_00241321.localPosition = new Vector3(360f, 0f, -10f);
					_0024effParticle_00241321.particleSystem.Play();
					_0024timer_00241322 = 0f;
					goto case 2;
				case 2:
					if (_0024timer_00241322 < 1f)
					{
						_0024timer_00241322 += Time.deltaTime / 1f;
						_0024effParticle_00241321.localPosition = Vector3.Lerp(new Vector3(360f, 0f, -10f), new Vector3(-50f, 0f, -10f), _0024timer_00241322);
						result = (YieldDefault(2) ? 1 : 0);
						break;
					}
					_0024eff_00241320.transform.localPosition = new Vector3(0f, 0f, -5f);
					_0024effParticle_00241321.particleSystem.Stop();
					UnityEngine.Object.Destroy(_0024eff_00241320, 5f);
					_0024eff_00241320 = null;
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal SkillItem _0024self__00241324;

		public _0024showEffectView_00241319(SkillItem self_)
		{
			_0024self__00241324 = self_;
		}

		public override IEnumerator<object> GetEnumerator()
		{
			return new _0024(_0024self__00241324);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024showEffectCompleted_00241325 : GenericGenerator<object>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<object>, IEnumerator
		{
			internal GameObject _0024eff_00241326;

			internal UIFilledSprite _0024progressSprite_00241327;

			internal Transform _0024effParticle_00241328;

			internal float _0024timer_00241329;

			internal SkillItem _0024self__00241330;

			public _0024(SkillItem self_)
			{
				_0024self__00241330 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					_0024eff_00241326 = ((GameObject)UnityEngine.Object.Instantiate(Resources.Load("Prefabs/UI/SkillsUpgradeCompleted") as GameObject)) as GameObject;
					_0024eff_00241326.transform.parent = _0024self__00241330.transform;
					_0024eff_00241326.transform.localPosition = Vector3.zero;
					_0024eff_00241326.transform.localScale = Vector3.one;
					_0024progressSprite_00241327 = ((UIFilledSprite)_0024eff_00241326.transform.Find("Progress").GetComponent(typeof(UIFilledSprite))) as UIFilledSprite;
					_0024effParticle_00241328 = _0024eff_00241326.transform.Find("Effect");
					(_0024progressSprite_00241327 as UISprite).spriteName = "bgGold" + LocalizationSystem.getPostfix();
					_0024effParticle_00241328.localPosition = new Vector3(360f, 0f, -10f);
					_0024effParticle_00241328.particleSystem.Play();
					_0024timer_00241329 = 0f;
					goto case 2;
				case 2:
					if (_0024timer_00241329 < 1f)
					{
						_0024timer_00241329 += Time.deltaTime / 1f;
						_0024progressSprite_00241327.fillAmount = _0024timer_00241329;
						_0024effParticle_00241328.localPosition = Vector3.Lerp(new Vector3(360f, 0f, -10f), new Vector3(-50f, 0f, -10f), _0024timer_00241329);
						result = (YieldDefault(2) ? 1 : 0);
						break;
					}
					UnityEngine.Object.Destroy(_0024progressSprite_00241327.gameObject);
					_0024eff_00241326.transform.localPosition = new Vector3(0f, 0f, -5f);
					_0024effParticle_00241328.particleSystem.Stop();
					_0024progressSprite_00241327.fillAmount = 0f;
					UnityEngine.Object.Destroy(_0024eff_00241326, 5f);
					_0024eff_00241326 = null;
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal SkillItem _0024self__00241331;

		public _0024showEffectCompleted_00241325(SkillItem self_)
		{
			_0024self__00241331 = self_;
		}

		public override IEnumerator<object> GetEnumerator()
		{
			return new _0024(_0024self__00241331);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024changeToCompleted_00241332 : GenericGenerator<Coroutine>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<Coroutine>, IEnumerator
		{
			internal SkillItem _0024self__00241333;

			public _0024(SkillItem self_)
			{
				_0024self__00241333 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if (_0024self__00241333.processingCompleted)
					{
						goto case 1;
					}
					_0024self__00241333.costLabel.gameObject.SetActive(value: false);
					if (PlayerPrefsExt.GetInt("Skills." + _0024self__00241333.key + ".completed", 0) == 0)
					{
						_0024self__00241333.processingCompleted = true;
						result = (Yield(2, _0024self__00241333.StartCoroutine_Auto(_0024self__00241333.showEffectCompleted())) ? 1 : 0);
						break;
					}
					goto IL_00a7;
				case 2:
					_0024self__00241333.processingCompleted = false;
					goto IL_00a7;
				case 1:
					{
						result = 0;
						break;
					}
					IL_00a7:
					PlayerPrefsExt.SetInt("Skills." + _0024self__00241333.key + ".completed", 1);
					(_0024self__00241333.headerLabel as UIWidget).color = new Color32(156, 106, 9, byte.MaxValue);
					(_0024self__00241333.descrLabel as UIWidget).color = new Color32(156, 106, 9, byte.MaxValue);
					(_0024self__00241333.progressLabel as UIWidget).color = new Color32(156, 106, 9, byte.MaxValue);
					_0024self__00241333.backAll.atlas = _0024self__00241333.atlasLang;
					_0024self__00241333.backAll.spriteName = "bgGold" + LocalizationSystem.getPostfix();
					(_0024self__00241333.headerLabel as UILabel).effectStyle = UILabel.Effect.None;
					(_0024self__00241333.descrLabel as UILabel).effectStyle = UILabel.Effect.None;
					_0024self__00241333.buttonObject.gameObject.SetActive(value: false);
					_0024self__00241333.backIcon.gameObject.SetActive(value: false);
					_0024self__00241333.progressIconSlide.gameObject.SetActive(value: false);
					_0024self__00241333.progressIcon.gameObject.SetActive(value: false);
					YieldDefault(1);
					goto case 1;
				}
				return (byte)result != 0;
			}
		}

		internal SkillItem _0024self__00241334;

		public _0024changeToCompleted_00241332(SkillItem self_)
		{
			_0024self__00241334 = self_;
		}

		public override IEnumerator<Coroutine> GetEnumerator()
		{
			return new _0024(_0024self__00241334);
		}
	}

	public int maxSteps;

	public float value;

	public string key;

	public UISlicedSprite progressSprite;

	public UILabel progressLabel;

	public UIFilledSprite iconSprite;

	public UILabel costLabel;

	public UISprite button;

	public GameObject progressIcon;

	public GameObject progressIconSlide;

	public GameObject buttonObject;

	public GameObject backIcon;

	public UIWidget headerLabel;

	public UIWidget descrLabel;

	public UISprite backAll;

	public UIAtlas atlasLang;

	public UIAtlas atlasMenu;

	private string sourceLevelLabel;

	private float progressStartX;

	public SkillsContainer skillsContainer;

	private bool processingCompleted;

	public override int currentStep
	{
		get
		{
			return PlayerPrefsExt.GetInt(key + ".currentValue", 0);
		}
		set
		{
			PlayerPrefsExt.SetInt(key + ".currentValue", value);
			updateSprites();
		}
	}

	public override int currentCost
	{
		get
		{
			int num = currentStep + 1;
			return (num % 2 != 0) ? ((num + 1) / 2) : (num / 2);
		}
	}

	public SkillItem()
	{
		maxSteps = 10;
		key = string.Empty;
	}

	public virtual string getTitle()
	{
		return (headerLabel as UILabel).text;
	}

	private void updateValueExternal()
	{
		skillsContainer.updateValueExternal();
	}

	public virtual void updateValue()
	{
		updateValues();
	}

	public virtual void Start()
	{
		if ((bool)progressLabel)
		{
			sourceLevelLabel = progressLabel.text;
		}
		if ((bool)progressSprite)
		{
			progressStartX = progressSprite.transform.localScale.x;
		}
		progressLabel.depth = 1;
		headerLabel.depth = 1;
		descrLabel.depth = 1;
		updateValues();
	}

	public virtual bool addValue()
	{
		currentStep++;
		int result;
		if (currentStep <= maxSteps)
		{
			GlobalEvents.OnSkillUp(key, maxSteps, currentStep);
			Service.user.properties.addValue(key + ".currentValue", 1);
			if (sfx != null)
			{
				SFXEventBehaviour.SoundList.SoundFiles soundFile = SFXEventBehaviour.SoundList.SoundFiles.MenuSkillUp1;
				switch (currentStep)
				{
				case 1:
					soundFile = SFXEventBehaviour.SoundList.SoundFiles.MenuSkillUp1;
					break;
				case 2:
					soundFile = SFXEventBehaviour.SoundList.SoundFiles.MenuSkillUp2;
					break;
				case 3:
					soundFile = SFXEventBehaviour.SoundList.SoundFiles.MenuSkillUp3;
					break;
				case 4:
					soundFile = SFXEventBehaviour.SoundList.SoundFiles.MenuSkillUp4;
					break;
				case 5:
					soundFile = SFXEventBehaviour.SoundList.SoundFiles.MenuSkillUp5;
					break;
				case 6:
					soundFile = SFXEventBehaviour.SoundList.SoundFiles.MenuSkillUp6;
					break;
				case 7:
					soundFile = SFXEventBehaviour.SoundList.SoundFiles.MenuSkillUp7;
					break;
				case 8:
					soundFile = SFXEventBehaviour.SoundList.SoundFiles.MenuSkillUp8;
					break;
				case 9:
					soundFile = SFXEventBehaviour.SoundList.SoundFiles.MenuSkillUp9;
					break;
				case 10:
					soundFile = SFXEventBehaviour.SoundList.SoundFiles.MenuSkillUp10;
					break;
				}
				sfx.Play(soundFile);
				if (currentStep == maxSteps)
				{
					sfx.Play(SFXEventBehaviour.SoundList.SoundFiles.MenuSkillCompleted);
				}
			}
			result = 1;
		}
		else
		{
			currentStep = maxSteps;
			result = 0;
		}
		return (byte)result != 0;
	}

	public virtual int getValue()
	{
		float f = value * (float)currentStep / (float)maxSteps;
		return Mathf.CeilToInt(f);
	}

	public virtual float getValueProc()
	{
		return (float)currentStep * 100f / (float)maxSteps;
	}

	public virtual void save()
	{
		PlayerPrefsExt.SetIntSecure("Skills." + key + ".value", getValue());
		PlayerPrefs.Save();
		Skills.updateValueKeyCache(key, getValue());
	}

	public virtual void upgradeSkill(GameObject castObject)
	{
		if (Skills.getLevelPoints() >= currentCost)
		{
			Skills.addValue(1, this, currentCost);
			updateValueExternal();
		}
	}

	public virtual IEnumerator showEffectView()
	{
		return new _0024showEffectView_00241319(this).GetEnumerator();
	}

	public virtual IEnumerator showEffectCompleted()
	{
		return new _0024showEffectCompleted_00241325(this).GetEnumerator();
	}

	private IEnumerator changeToCompleted()
	{
		return new _0024changeToCompleted_00241332(this).GetEnumerator();
	}

	private void changeToNonCompleted()
	{
		PlayerPrefsExt.SetInt("Skills." + key + ".completed", 0);
		(costLabel as UIWidget).color = new Color32(241, 223, 165, byte.MaxValue);
		(headerLabel as UIWidget).color = new Color32(241, 223, 165, byte.MaxValue);
		(descrLabel as UIWidget).color = new Color32(241, 223, 165, byte.MaxValue);
		(progressLabel as UIWidget).color = new Color32(241, 223, 165, byte.MaxValue);
		backAll.atlas = atlasMenu;
		backAll.spriteName = "bg";
		(costLabel as UILabel).effectStyle = UILabel.Effect.Shadow;
		(headerLabel as UILabel).effectStyle = UILabel.Effect.Shadow;
		(descrLabel as UILabel).effectStyle = UILabel.Effect.Shadow;
		costLabel.gameObject.SetActive(value: true);
		buttonObject.gameObject.SetActive(value: true);
		backIcon.gameObject.SetActive(value: true);
		progressIconSlide.gameObject.SetActive(value: true);
		progressIcon.gameObject.SetActive(value: true);
	}

	public virtual void updateValues()
	{
		if (currentStep >= maxSteps)
		{
			StartCoroutine_Auto(changeToCompleted());
		}
		else
		{
			changeToNonCompleted();
		}
		if (Skills.getLevelPoints() >= currentCost)
		{
			button.spriteName = LocalizationSystem.getDeclination(currentCost, "buttonActiveOne", "buttonActive", "buttonActiveMany");
		}
		else
		{
			button.spriteName = LocalizationSystem.getDeclination(currentCost, "buttonDisabledOne", "buttonDisabled", "buttonDisabledMany");
		}
		updateSprites();
		insertValues();
	}

	private void updateSprites()
	{
		if ((bool)progressSprite)
		{
			float x = getValueProc() / 100f * progressStartX;
			Vector3 localScale = progressSprite.transform.localScale;
			float num = (localScale.x = x);
			Vector3 vector = (progressSprite.transform.localScale = localScale);
		}
		if ((bool)iconSprite)
		{
			iconSprite.fillAmount = getValueProc() / 100f;
		}
	}

	private void insertValues()
	{
		if ((bool)progressLabel)
		{
			string text = sourceLevelLabel;
			text = text.Replace("##", currentStep.ToString());
			text = text.Replace("$$", maxSteps.ToString());
			progressLabel.text = text;
		}
		if ((bool)costLabel)
		{
			costLabel.text = currentCost.ToString();
		}
	}
}
