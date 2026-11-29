public abstract class WindowExt : IgnoreTime
{
	public void hideExt()
	{
		hide();
	}

	public void showExt()
	{
		show();
	}

	public void showExt(float time)
	{
		show(time);
	}

	public abstract void hide();

	public abstract void show();

	public abstract void show(float time);
}
