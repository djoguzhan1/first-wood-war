using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using Boo.Lang.Runtime;
using UnityEngine;

[Serializable]
public class LinkerVillageIcon : MonoBehaviourExt
{
	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024hideMining_00241254 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			internal float _0024time_00241255;

			internal LinkerVillageIcon _0024self__00241256;

			public _0024(float time, LinkerVillageIcon self_)
			{
				_0024time_00241255 = time;
				_0024self__00241256 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					result = (Yield(2, new WaitForSeconds(_0024time_00241255)) ? 1 : 0);
					break;
				case 2:
					_0024self__00241256.miningIcon.gameObject.SetActive(value: false);
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal float _0024time_00241257;

		internal LinkerVillageIcon _0024self__00241258;

		public _0024hideMining_00241254(float time, LinkerVillageIcon self_)
		{
			_0024time_00241257 = time;
			_0024self__00241258 = self_;
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			return new _0024(_0024time_00241257, _0024self__00241258);
		}
	}

	private Vector3 _scale;

	public float scaleFactorBig;

	public float scaleFactorNormal;

	public GameObject panel;

	public UISprite miningSprite;

	public Transform miningIcon;

	public UISprite miningIconIcon;

	public UISprite icon;

	public TextMesh costLabel;

	public TextMesh lvlLabel;

	public GameObject lvlBack;

	public UISprite[] progressSpritePlayer;

	public float[] values;

	public bool[] players;

	public EventSendMessage eventSendMessage;

	private float progressValue;

	private int ownerId;

	private int playerIdToCatch;

	private bool isOwner;

	private float value;

	private bool progressClear;

	public ICallable onCatch;

	public ICallable onStartCatch;

	private bool canUpgrade;

	private int lastLevelId;

	private int lastPlayerId;

	public LinkerVillageIcon()
	{
		_scale = Vector3.zero;
		scaleFactorBig = 2f;
		scaleFactorNormal = 1f;
		values = new float[5];
		players = new bool[5];
	}

	public virtual void init(bool canUpgrade)
	{
		_scale = Vector3.one;
		panel = App.barsPanel3D.gameObject;
		this.canUpgrade = canUpgrade;
		if (!this.canUpgrade)
		{
			lvlBack.SetActive(value: false);
			lvlLabel.gameObject.SetActive(value: false);
		}
	}

	public virtual void setReceiverTag(string tag)
	{
		if (eventSendMessage != null)
		{
			eventSendMessage.gameObject.tag = tag;
		}
	}

	public virtual void setReceiver(GameObject go)
	{
		if (eventSendMessage != null)
		{
			eventSendMessage.receiver = go;
		}
	}

	public virtual void setLevel(int level)
	{
		if (lvlLabel != null)
		{
			lvlLabel.text = level.ToString();
		}
		tweenScaleLevel(level);
	}

	public virtual void hide()
	{
	}

	public virtual void show(float miningTime)
	{
		if (lvlLabel != null)
		{
			if (canUpgrade)
			{
				lvlLabel.gameObject.SetActive(value: true);
			}
			else
			{
				lvlLabel.gameObject.SetActive(value: false);
			}
		}
		if (miningTime == 0f)
		{
			miningIcon.gameObject.SetActive(value: false);
		}
	}

	public virtual void setCost(float cost)
	{
		costLabel.text = cost.ToString();
	}

	public virtual void setCost(string cost)
	{
		costLabel.text = cost;
	}

	public virtual void setIcon(string icon)
	{
		this.icon.spriteName = icon;
		miningIconIcon.spriteName = icon;
	}

	public virtual void setMiningProgress(float time, float stepTime)
	{
		if (!(miningSprite == null))
		{
			float num = stepTime - Time.time;
			float fillAmount = num * 100f / time / 100f;
			(miningSprite as UIFilledSprite).fillAmount = fillAmount;
		}
	}

	public virtual void onMining()
	{
		Color white = Color.white;
		miningIcon.gameObject.SetActive(value: true);
		miningIconIcon.color = white;
		miningIcon.localPosition = new Vector3(0f, -20f, 0f);
		white.a = 0f;
		TweenPosition.Begin(miningIcon.gameObject, 2f, new Vector3(0f, 150f, 0f));
		TweenColor.Begin(miningIconIcon.gameObject, 2f, white);
		if (!gameObject.activeInHierarchy)
		{
			miningIcon.gameObject.SetActive(value: false);
		}
		else
		{
			StartCoroutine(hideMining(2f));
		}
	}

	private IEnumerator hideMining(float time)
	{
		return new _0024hideMining_00241254(time, this).GetEnumerator();
	}

	public virtual void setProgress()
	{
		for (int i = 0; i < progressSpritePlayer.Length; i++)
		{
			(progressSpritePlayer[i] as UIFilledSprite).fillAmount = values[i];
		}
	}

	public virtual void resetProgress()
	{
		for (int i = 0; i < progressSpritePlayer.Length; i++)
		{
			values[i] = 0f;
		}
	}

	public virtual void clearPlayers(int ownerId)
	{
		players = new bool[5];
	}

	public virtual void addPlayer(int playerId)
	{
		if (playerId != 0)
		{
			if (!players[playerId - 1])
			{
				onStartCatch.Call(new object[1] { playerId });
			}
			players[playerId - 1] = true;
		}
	}

	public virtual int getPlayerCatch()
	{
		return playerIdToCatch;
	}

	public virtual bool isProgressClearFor(int playerId)
	{
		return playerId != 0 && !(values[playerId - 1] < 1f);
	}

	private void tweenScaleLevel(int levelId)
	{
		if (lastLevelId != levelId)
		{
			lastLevelId = levelId;
			Vector3 localScale = _scale * scaleFactorBig;
			Vector3 scale = _scale * scaleFactorNormal;
			transform.localScale = localScale;
			TweenScale.Begin(gameObject, 0.5f, scale);
		}
	}

	private void tweenScale(int playerId)
	{
		if (lastPlayerId != playerId)
		{
			lastPlayerId = playerId;
			Vector3 localScale = _scale * scaleFactorBig;
			Vector3 scale = _scale * scaleFactorNormal;
			transform.localScale = localScale;
			TweenScale.Begin(gameObject, 0.5f, scale);
		}
	}

	public virtual void checkProgress(float timeToCatch)
	{
		int num = 0;
		int num2 = 0;
		for (num = 0; num < progressSpritePlayer.Length; num++)
		{
			if (players[num])
			{
				num2++;
			}
		}
		if (num2 == 0)
		{
			return;
		}
		float num3 = 0f;
		for (num = 0; num < values.Length; num++)
		{
			num3 += values[num];
		}
		for (num = 0; num < progressSpritePlayer.Length; num++)
		{
			if (players[num])
			{
				if (!(num3 >= 1f))
				{
					values[num] += Time.deltaTime / timeToCatch;
				}
			}
			else
			{
				values[num] -= Time.deltaTime / timeToCatch;
			}
			if (!(values[num] < 1f))
			{
				values[num] = 1f;
				if (!RuntimeServices.EqualityOperator(onCatch, null))
				{
					onCatch.Call(new object[1] { num + 1 });
					tweenScale(num + 1);
				}
			}
			if (!(values[num] > 0f))
			{
				values[num] = 0f;
			}
		}
		setProgress();
	}
}
