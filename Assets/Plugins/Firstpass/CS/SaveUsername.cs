using MEService;

public class SaveUsername : MonoBehaviourExt
{
	public UIInput label;

	private string username;

	public void OnEnable()
	{
		SetName();
	}

	public void SetName()
	{
		label.text = Service.user.username;
	}

	public void OnSave()
	{
		username = label.text;
		Service.user.tmpName = Service.user.username;
		Service.user.username = username;
		Service.SaveUserData(OnSaved, WWW.Method.SaveUserName);
	}

	private void OnSaved(WWW.ResponseState state, User user)
	{
		if (Service.user.username == user.username)
		{
			username = user.username;
			PlayerPrefsExt.SetString("userName", user.username);
			ShopMainBridge.ShowNameSaved();
		}
		else
		{
			user.username = user.tmpName;
			username = user.username;
			user.tmpName = string.Empty;
			ShopMainBridge.ShowNameIncorrect();
		}
		Service.user.username = username;
		SetName();
	}
}
