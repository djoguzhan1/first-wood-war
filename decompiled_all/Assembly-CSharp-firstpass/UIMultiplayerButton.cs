using MEService;
using UnityEngine;

public class UIMultiplayerButton : MonoBehaviourExt
{
	public UIWidget icon;

	public UILabel label;

	public int costGold;

	public int awardGold;

	public int awardExp;

	public int groupId;

	public bool disabled;

	private float checkPlayersCurrentTime;

	private float checkPlayersTime = 2f;

	private bool highlightStarted;

	public void OnEnable()
	{
		Binding.OnInternetStateChanged += onInternetStateChanged;
		onInternetStateChanged(Service.instance.internetState);
		updateState();
	}

	public void OnDisable()
	{
		Binding.OnInternetStateChanged -= onInternetStateChanged;
	}

	public void OnShowMultiplayerWindowDo()
	{
		if (!disabled)
		{
			if (PlayerPrefsExt.GetInt("ResourcesGold", 0) < costGold)
			{
				ShopMainBridge.ShowNoMoney();
				return;
			}
			PlayerPrefsExt.SetInt("Multiplayer.cost", costGold);
			PlayerPrefsExt.SetInt("Multiplayer.awardCost", awardGold);
			PlayerPrefsExt.SetInt("Multiplayer.awardExp", awardExp);
			PlayerPrefsExt.SetInt("Multiplayer.group", groupId);
			base.gameObject.SendMessage("showMultiplayerWindow", SendMessageOptions.DontRequireReceiver);
		}
	}

	public void Update()
	{
		if (Time.time > checkPlayersCurrentTime)
		{
			checkPlayersCurrentTime = Time.time + checkPlayersTime;
			updateState();
		}
	}

	public void updateState()
	{
		Color color = icon.color;
		enableButton();
	}

	private void onInternetStateChanged(InternetState state)
	{
		if (state == InternetState.Connected)
		{
			enableButton();
		}
		else
		{
			disableButton();
		}
	}

	public void updateActivity(int activity)
	{
		if (activity == 0)
		{
			startHightlightButton();
		}
		else
		{
			stopHightlightButton();
		}
	}

	private void startHightlightButton()
	{
		if (!highlightStarted)
		{
			highlightStarted = true;
			base.particleSystem.Play();
			enableButton();
		}
	}

	private void stopHightlightButton()
	{
		if (highlightStarted)
		{
			highlightStarted = false;
			base.particleSystem.Stop();
			enableButton();
		}
	}

	private void enableButton()
	{
		Color color = icon.color;
		color.a = ((!highlightStarted) ? 0.8f : 1f);
		disabled = false;
		icon.color = color;
	}

	private void disableButton()
	{
		Color color = icon.color;
		color.a = 0.5f;
		disabled = true;
		icon.color = color;
	}
}
